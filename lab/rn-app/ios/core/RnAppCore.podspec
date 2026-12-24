Pod::Spec.new do |s|
  s.name = "RnAppCore"
  s.version = "0.1.0"
  s.summary = "The app's Rust module (lab/rn-app/core) and its React Native calls and view."
  s.homepage = "https://github.com/dary-dc/wt-pacs"
  s.license = "UNLICENSED"
  s.author = "wt-pacs"
  s.source = { :path => "." }
  s.platforms = { :ios => "15.1" }
  s.source_files = "*.{h,m}"
  s.vendored_libraries = "lib/librn_app_core.a", "lib/libdecode.a"
  s.frameworks = "Metal", "QuartzCore", "CoreGraphics", "UIKit", "Security"
  s.libraries = "c++"
  s.dependency "React-Core"
end
