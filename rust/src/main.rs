#![forbid(unsafe_code)]
//! Hex-framed single-line stdin/stdout worker binary for `keystone-org`.
//!
//! Protocol:
//! - Launched with `--worker`
//! - Reads one hex-encoded UTF-8 JSON line per request from stdin
//! - Writes one hex-encoded UTF-8 JSON line per response to stdout and flushes
//!
//! Request JSON shape (minimal zero-dep parser):
//! `{"collapse_threshold":0.5,"keystone_threshold":0.2,"nodes":[{"id":"a","footprint":1.0}],"edges":[{"source":"b","target":"a","weight":1.0}]}`

use std::io::{self, BufRead, Write};

use keystone_org_core::{simulate_trophic_cascade, EdgeSpec, NodeSpec};

fn decode_hex(hex_str: &str) -> Result<String, String> {
    let clean = hex_str.trim();
    if clean.len() % 2 != 0 {
        return Err("odd hex length".to_string());
    }
    let mut bytes = Vec::with_capacity(clean.len() / 2);
    let raw = clean.as_bytes();
    let mut i = 0;
    while i < raw.len() {
        let hi = hex_nibble(raw[i])?;
        let lo = hex_nibble(raw[i + 1])?;
        bytes.push((hi << 4) | lo);
        i += 2;
    }
    String::from_utf8(bytes).map_err(|e| format!("invalid utf8: {e}"))
}

fn hex_nibble(b: u8) -> Result<u8, String> {
    match b {
        b'0'..=b'9' => Ok(b - b'0'),
        b'a'..=b'f' => Ok(b - b'a' + 10),
        b'A'..=b'F' => Ok(b - b'A' + 10),
        _ => Err(format!("invalid hex byte: {b}")),
    }
}

fn encode_hex(text: &str) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(text.len() * 2);
    for &b in text.as_bytes() {
        out.push(HEX[(b >> 4) as usize] as char);
        out.push(HEX[(b & 0x0f) as usize] as char);
    }
    out
}

fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

#[derive(Debug, Clone)]
#[allow(dead_code)]
enum JsonVal {
    Null,
    Bool(bool),
    Num(f64),
    Str(String),
    Arr(Vec<JsonVal>),
    Obj(Vec<(String, JsonVal)>),
}

struct Parser<'a> {
    bytes: &'a [u8],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(s: &'a str) -> Self {
        Self {
            bytes: s.as_bytes(),
            pos: 0,
        }
    }

    fn skip_ws(&mut self) {
        while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
            self.pos += 1;
        }
    }

    fn peek(&mut self) -> Option<u8> {
        self.skip_ws();
        self.bytes.get(self.pos).copied()
    }

    fn parse_val(&mut self) -> Result<JsonVal, String> {
        match self.peek() {
            Some(b'{') => self.parse_obj(),
            Some(b'[') => self.parse_arr(),
            Some(b'"') => self.parse_str().map(JsonVal::Str),
            Some(b't') => self.expect_lit(b"true", JsonVal::Bool(true)),
            Some(b'f') => self.expect_lit(b"false", JsonVal::Bool(false)),
            Some(b'n') => self.expect_lit(b"null", JsonVal::Null),
            Some(b'-') | Some(b'0'..=b'9') => self.parse_num(),
            Some(other) => Err(format!("unexpected byte: {other}")),
            None => Err("unexpected EOF".to_string()),
        }
    }

    fn expect_lit(&mut self, lit: &[u8], val: JsonVal) -> Result<JsonVal, String> {
        if self.bytes[self.pos..].starts_with(lit) {
            self.pos += lit.len();
            Ok(val)
        } else {
            Err("invalid literal".to_string())
        }
    }

    fn parse_str(&mut self) -> Result<String, String> {
        self.skip_ws();
        if self.bytes.get(self.pos) != Some(&b'"') {
            return Err("expected '\"'".to_string());
        }
        self.pos += 1;
        let mut out = String::new();
        while self.pos < self.bytes.len() {
            let b = self.bytes[self.pos];
            self.pos += 1;
            if b == b'"' {
                return Ok(out);
            }
            if b == b'\\' {
                if self.pos >= self.bytes.len() {
                    return Err("unterminated escape".to_string());
                }
                let esc = self.bytes[self.pos];
                self.pos += 1;
                match esc {
                    b'"' => out.push('"'),
                    b'\\' => out.push('\\'),
                    b'/' => out.push('/'),
                    b'n' => out.push('\n'),
                    b'r' => out.push('\r'),
                    b't' => out.push('\t'),
                    b'u' => {
                        if self.pos + 4 > self.bytes.len() {
                            return Err("short \\u escape".to_string());
                        }
                        let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                            .map_err(|_| "bad \\u".to_string())?;
                        let code = u32::from_str_radix(hex, 16)
                            .map_err(|_| "bad \\u hex".to_string())?;
                        let ch = char::from_u32(code).unwrap_or('\u{FFFD}');
                        out.push(ch);
                        self.pos += 4;
                    }
                    _ => return Err("unknown escape".to_string()),
                }
            } else {
                // Handle UTF-8 multi-byte sequences cleanly
                if b < 0x80 {
                    out.push(b as char);
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && (self.bytes[self.pos] & 0b1100_0000) == 0b1000_0000 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|_| "invalid utf8 in string".to_string())?;
                    out.push_str(slice);
                }
            }
        }
        Err("unterminated string".to_string())
    }

    fn parse_num(&mut self) -> Result<JsonVal, String> {
        let start = self.pos;
        while self.pos < self.bytes.len() {
            let b = self.bytes[self.pos];
            if b.is_ascii_digit() || matches!(b, b'-' | b'+' | b'.' | b'e' | b'E') {
                self.pos += 1;
            } else {
                break;
            }
        }
        let s = std::str::from_utf8(&self.bytes[start..self.pos])
            .map_err(|_| "bad number".to_string())?;
        let n: f64 = s.parse().map_err(|_| format!("invalid float: {s}"))?;
        Ok(JsonVal::Num(n))
    }

    fn parse_arr(&mut self) -> Result<JsonVal, String> {
        self.pos += 1; // '['
        let mut items = Vec::new();
        if self.peek() == Some(b']') {
            self.pos += 1;
            return Ok(JsonVal::Arr(items));
        }
        loop {
            items.push(self.parse_val()?);
            match self.peek() {
                Some(b',') => self.pos += 1,
                Some(b']') => {
                    self.pos += 1;
                    return Ok(JsonVal::Arr(items));
                }
                _ => return Err("expected ',' or ']'".to_string()),
            }
        }
    }

    fn parse_obj(&mut self) -> Result<JsonVal, String> {
        self.pos += 1; // '{'
        let mut pairs = Vec::new();
        if self.peek() == Some(b'}') {
            self.pos += 1;
            return Ok(JsonVal::Obj(pairs));
        }
        loop {
            let key = self.parse_str()?;
            if self.peek() != Some(b':') {
                return Err("expected ':'".to_string());
            }
            self.pos += 1;
            let val = self.parse_val()?;
            pairs.push((key, val));
            match self.peek() {
                Some(b',') => self.pos += 1,
                Some(b'}') => {
                    self.pos += 1;
                    return Ok(JsonVal::Obj(pairs));
                }
                _ => return Err("expected ',' or '}'".to_string()),
            }
        }
    }
}

fn obj_get<'a>(pairs: &'a [(String, JsonVal)], key: &str) -> Option<&'a JsonVal> {
    pairs.iter().find(|(k, _)| k == key).map(|(_, v)| v)
}

fn handle_request(json_str: &str) -> Result<String, String> {
    let mut parser = Parser::new(json_str);
    let root = parser.parse_val()?;
    let pairs = match root {
        JsonVal::Obj(p) => p,
        _ => return Err("root must be JSON object".to_string()),
    };

    let collapse_threshold = match obj_get(&pairs, "collapse_threshold") {
        Some(JsonVal::Num(n)) => *n,
        _ => 0.5,
    };
    let keystone_threshold = match obj_get(&pairs, "keystone_threshold") {
        Some(JsonVal::Num(n)) => *n,
        _ => 0.2,
    };

    let mut nodes = Vec::new();
    if let Some(JsonVal::Arr(arr)) = obj_get(&pairs, "nodes") {
        for item in arr {
            if let JsonVal::Obj(np) = item {
                let id = match obj_get(np, "id") {
                    Some(JsonVal::Str(s)) => s.clone(),
                    _ => continue,
                };
                let footprint = match obj_get(np, "footprint") {
                    Some(JsonVal::Num(n)) => *n,
                    _ => 1.0,
                };
                nodes.push(NodeSpec { id, footprint });
            }
        }
    }

    let mut edges = Vec::new();
    if let Some(JsonVal::Arr(arr)) = obj_get(&pairs, "edges") {
        for item in arr {
            if let JsonVal::Obj(ep) = item {
                let source = match obj_get(ep, "source") {
                    Some(JsonVal::Str(s)) => s.clone(),
                    _ => continue,
                };
                let target = match obj_get(ep, "target") {
                    Some(JsonVal::Str(s)) => s.clone(),
                    _ => continue,
                };
                let weight = match obj_get(ep, "weight") {
                    Some(JsonVal::Num(n)) => *n,
                    _ => 1.0,
                };
                edges.push(EdgeSpec {
                    source,
                    target,
                    weight,
                });
            }
        }
    }

    let impacts = simulate_trophic_cascade(&nodes, &edges, collapse_threshold, keystone_threshold);
    let mut out = String::from("{\"ok\":true,\"impacts\":[");
    for (idx, imp) in impacts.iter().enumerate() {
        if idx > 0 {
            out.push(',');
        }
        out.push_str("{\"node_id\":");
        out.push_str(&json_escape(&imp.node_id));
        out.push_str(&format!(
            ",\"footprint\":{:.12},\"direct_dependents\":{},\"total_collapsed\":{},\"collapse_ratio\":{:.12},\"keystone_index\":{:.12},\"is_keystone\":{},\"collapsed_nodes\":[",
            imp.footprint,
            imp.direct_dependents,
            imp.total_collapsed,
            imp.collapse_ratio,
            imp.keystone_index,
            if imp.is_keystone { "true" } else { "false" }
        ));
        for (cidx, cname) in imp.collapsed_nodes.iter().enumerate() {
            if cidx > 0 {
                out.push(',');
            }
            out.push_str(&json_escape(cname));
        }
        out.push_str("]}");
    }
    out.push_str("]}");
    Ok(out)
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if !args.iter().any(|a| a == "--worker") {
        eprintln!("Usage: keystone-org-worker --worker");
        std::process::exit(2);
    }

    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out_lock = stdout.lock();

    for line_res in stdin.lock().lines() {
        let line = match line_res {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim().is_empty() {
            continue;
        }
        let resp_json = match decode_hex(&line).and_then(|req| handle_request(&req)) {
            Ok(json) => json,
            Err(err) => format!("{{\"ok\":false,\"error\":{}}}", json_escape(&err)),
        };
        let encoded = encode_hex(&resp_json);
        let _ = writeln!(out_lock, "{encoded}");
        let _ = out_lock.flush();
    }
}
