// The product's modules are imported from the repository by path; the one that reads the page's URL is stood in.
const path = require("path");
const { getDefaultConfig, mergeConfig } = require("@react-native/metro-config");

const ROOT = path.resolve(__dirname, "../..");
const STAND_INS = { [path.join(ROOT, "client/decode/wasm-glue.js")]: path.join(__dirname, "stand-ins/wasm-glue.js") };

module.exports = mergeConfig(getDefaultConfig(__dirname), {
  watchFolders: [path.join(ROOT, "client")],
  resolver: {
    nodeModulesPaths: [path.join(__dirname, "node_modules")],
    resolveRequest: (context, name, platform) => {
      const found = context.resolveRequest(context, name, platform);
      return found.type === "sourceFile" && STAND_INS[found.filePath] ? { type: "sourceFile", filePath: STAND_INS[found.filePath] } : found;
    },
  },
});
