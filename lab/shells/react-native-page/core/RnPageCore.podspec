require "json"

package = JSON.parse(File.read(File.join(__dir__, "package.json")))

Pod::Spec.new do |s|
  s.name         = "RnPageCore"
  s.version      = package["version"]
  s.summary      = package["description"]
  s.homepage     = "https://github.com/dary-dc/wt-pacs"
  s.license      = package["license"]
  s.authors      = "wt-pacs"
  s.platforms    = { :ios => min_ios_version_supported }
  s.source       = { :git => "https://github.com/dary-dc/wt-pacs.git" }

  s.source_files = ["cpp/**/*.{h,hpp,cpp}"]
  # The Rust core and the decoders, built by the workflow into native/ios/.
  s.vendored_libraries = ["native/ios/librn_page_core.a", "native/ios/libdecode.a"]
  s.libraries = "c++"

  load "nitrogen/generated/ios/RnPageCore+autolinking.rb"
  add_nitrogen_files(s)

  s.dependency "React-jsi"
  s.dependency "React-callinvoker"
  install_modules_dependencies(s)
end
