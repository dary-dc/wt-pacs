// Bundle Mode forwards a worklet's relative imports only from the paths named: the app's own worklets import its modules.
module.exports = {
  presets: ["module:@react-native/babel-preset"],
  plugins: [["react-native-worklets/plugin", { bundleMode: true, importForwarding: { relativePaths: ["shells/react-native-page"] } }]],
};
