"""Writes the copier our page and JavaScriptCore run: copy(s, n, dst) stores the n 16-bit units of string s at dst in
its own memory, by wasm:js-string's charCodeAt. strings_wasm.py OUT.wasm"""
import sys


def section(kind, body):
    return bytes([kind, len(body)]) + body


def name(text):
    return bytes([len(text)]) + text.encode()


EXTERNREF, I32 = 0x6F, 0x7F
types = bytes([2, 0x60, 2, EXTERNREF, I32, 1, I32, 0x60, 3, EXTERNREF, I32, I32, 0])
imports = bytes([1]) + name("wasm:js-string") + name("charCodeAt") + bytes([0, 0])
functions = bytes([1, 1])
memory = bytes([1, 0, 32])  # pages of 64 KiB: room for a MiB of units and the copy's check
exports = bytes([2]) + name("memory") + bytes([2, 0]) + name("copy") + bytes([0, 1])
s, n, dst, i = 0, 1, 2, 3
code = bytes([
    1, 1, I32,
    0x02, 0x40, 0x03, 0x40,
    0x20, i, 0x20, n, 0x4F, 0x0D, 1,
    0x20, dst, 0x20, i, 0x20, i, 0x6A, 0x6A,
    0x20, s, 0x20, i, 0x10, 0,
    0x3B, 1, 0,
    0x20, i, 0x41, 1, 0x6A, 0x21, i,
    0x0C, 0,
    0x0B, 0x0B, 0x0B,
])
codes = bytes([1, len(code)]) + code
module = b"\0asm" + bytes([1, 0, 0, 0]) + b"".join(
    section(k, b) for k, b in [(1, types), (2, imports), (3, functions), (5, memory), (7, exports), (10, codes)])
open(sys.argv[1], "wb").write(module)
