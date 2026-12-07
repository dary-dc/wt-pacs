# The theory probe: claude/snapped-quad's paint-worker.js with the quad's corners moved E px out from the kept whole pixels,
# the texture coordinates from the same map, and PR 506's scissor keeping the box. Run from a checkout of 7dbd22302:
#   cp client/paint/paint-worker.js /tmp/snap-worker.js; python3 probe-offset.py /tmp/snap-worker.js E > client/paint/paint-worker.js
#   NODE_PATH=$(npm root -g) node client/paint/check.mjs > probe-out-E.txt; git checkout client/paint/paint-worker.js
import sys
src, e = sys.argv[1], sys.argv[2]
s = open(src).read()
s = s.replace("  const kept = [[left, top], [right, top], [left, bottom], [right, bottom]];",
              f"  const E = {e};\n  const kept = [[left - E, top - E], [right + E, top - E], [left - E, bottom + E], [right + E, bottom + E]];")
s = s.replace("  return { corner, coord };",
              "  return { corner, coord, box: { x: left, y: height - bottom, width: right - left, height: bottom - top } };")
s = s.replace("const { corner, coord } = placement(", "const { corner, coord, box } = placement(")
s = s.replace("  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n}",
              "  gl.enable(gl.SCISSOR_TEST);\n  gl.scissor(box.x, box.y, box.width, box.height);\n  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n  gl.disable(gl.SCISSOR_TEST);\n}")
assert s.count("SCISSOR_TEST") == 2 and "const E =" in s
sys.stdout.write(s)
