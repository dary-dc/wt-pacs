// The page's modules are taken from the repository by path; two are swapped: the painter, and the decoders' glue for a stand-in.
const path = require("path");
const { getDefaultConfig, mergeConfig } = require("@react-native/metro-config");
const { getBundleModeMetroConfig } = require("react-native-worklets/bundleMode");

const ROOT = path.resolve(__dirname, "../../..");
const SWAPPED = {
  [path.join(ROOT, "client/paint/paint-worker.js")]: path.join(__dirname, "painter.js"),
  [path.join(ROOT, "client/decode/wasm-glue.js")]: path.join(__dirname, "wasm-glue.js"),
};

const config = {
  watchFolders: [path.join(ROOT, "client")],
  transformer: { babelTransformerPath: path.join(__dirname, "transformer.js") },
  resolver: {
    nodeModulesPaths: [path.join(__dirname, "node_modules")],
    sourceExts: [...getDefaultConfig(__dirname).resolver.sourceExts, "wgsl"],
    resolveRequest: (context, name, platform) => {
      const found = context.resolveRequest(context, name, platform);
      return found.type === "sourceFile" && SWAPPED[found.filePath] ? { type: "sourceFile", filePath: SWAPPED[found.filePath] } : found;
    },
  },
};

module.exports = getBundleModeMetroConfig(mergeConfig(getDefaultConfig(__dirname), config));
// Not enumerable, so Metro's validation of its options does not see it; unchanged.sh reads it.
Object.defineProperty(module.exports, "SWAPPED", { value: SWAPPED });
