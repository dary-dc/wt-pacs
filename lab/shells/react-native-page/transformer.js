// A .wgsl file is bundled as its text, so the painter takes client/native's shader as it is. The page's files are
// taken as they are but for REWRITES: Metro refuses `import(x)` of a name known only at run time outside node_modules
// (metro-transform-worker getDynamicDepsBehavior), and these are the lab's options alone.
const path = require("path");
const upstream = require("@react-native/metro-babel-transformer");

const ROOT = path.resolve(__dirname, "../../..");
const NO_LAB = 'Promise.reject(new Error("no lab module in this app"))';
const REWRITES = {
  [path.join(ROOT, "client/view/view-worker.js")]: [
    ["import(lab.settle)", NO_LAB],
    ["import(lab.check)", NO_LAB],
  ],
};

function rewrite(filename, src) {
  for (const [from, to] of REWRITES[path.resolve(filename)] ?? []) {
    if (src.split(from).length !== 2) throw new Error(`${filename}: "${from}" is not there once`);
    src = src.replace(from, to);
  }
  return src;
}

module.exports.transform = (args) => {
  const src = args.filename.endsWith(".wgsl") ? `module.exports = ${JSON.stringify(args.src)};` : rewrite(args.filename, args.src);
  return upstream.transform({ ...args, src });
};
module.exports.REWRITES = REWRITES;
