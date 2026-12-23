#import <React/RCTBridgeModule.h>
#import <React/RCTViewManager.h>
#import <UIKit/UIKit.h>
#import "rn_app_core.h"

// The view the painter's image is shown in, unscaled (center, at the screen's scale): one at a time.
static __weak UIImageView *shown;

static NSString *take(char *s) {
  NSString *out = [NSString stringWithUTF8String:s];
  rn_free(s);
  return out;
}

static NSString *files(NSString *name) {
  NSString *dir = NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES).firstObject;
  return [dir stringByAppendingPathComponent:name];
}

// The JavaScript's calls, none carrying a frame: one queue for the calls, one for the wait on events.
@interface Core : NSObject <RCTBridgeModule>
@end

@implementation Core {
  dispatch_queue_t _calls;
  dispatch_queue_t _waits;
  NSMutableData *_rgba;
}

RCT_EXPORT_MODULE(Core)

- (instancetype)init {
  if ((self = [super init])) {
    _calls = dispatch_queue_create("core-calls", DISPATCH_QUEUE_SERIAL);
    _waits = dispatch_queue_create("core-events", DISPATCH_QUEUE_SERIAL);
  }
  return self;
}

+ (BOOL)requiresMainQueueSetup {
  return NO;
}

RCT_EXPORT_METHOD(launch : (RCTPromiseResolveBlock)resolve reject : (RCTPromiseRejectBlock)reject) {
  resolve([[NSUserDefaults standardUserDefaults] stringForKey:@"visit"] ?: @"plain");
}

RCT_EXPORT_METHOD(open : (NSString *)url cert : (NSString *)cert metadata : (NSString *)metadata resolve : (RCTPromiseResolveBlock)
                      resolve reject : (RCTPromiseRejectBlock)reject) {
  dispatch_async(_calls, ^{
    resolve(take(rn_open(url.UTF8String, cert.UTF8String, metadata.UTF8String)));
  });
}

RCT_EXPORT_METHOD(want : (NSString *)order resolve : (RCTPromiseResolveBlock)resolve reject : (RCTPromiseRejectBlock)reject) {
  dispatch_async(_calls, ^{
    resolve(take(rn_want(order.UTF8String)));
  });
}

RCT_EXPORT_METHOD(events : (double)waitMs resolve : (RCTPromiseResolveBlock)resolve reject : (RCTPromiseRejectBlock)reject) {
  dispatch_async(_waits, ^{
    resolve(take(rn_events((uint32_t)waitMs)));
  });
}

// `keep`, when not empty, names Documents/<keep>.rgba and .samples for the runner's reference.
RCT_EXPORT_METHOD(paint : (double)index display : (NSString *)display width : (double)width height : (double)height dpr : (double)
                      dpr keep : (NSString *)keep resolve : (RCTPromiseResolveBlock)resolve reject : (RCTPromiseRejectBlock)reject) {
  dispatch_async(_calls, ^{
    size_t w = (size_t)width, h = (size_t)height, size = w * h * 4;
    if (self->_rgba.length != size) self->_rgba = [NSMutableData dataWithLength:size];
    NSString *samples = keep.length ? files([keep stringByAppendingString:@".samples"]) : @"";
    NSString *answer = take(rn_paint((uint32_t)index, display.UTF8String, (uint32_t)w, (uint32_t)h, dpr, self->_rgba.mutableBytes, size,
                                     samples.UTF8String));
    if ([answer hasPrefix:@"{\"error\""]) return resolve(answer);
    if (keep.length) [self->_rgba writeToFile:files([keep stringByAppendingString:@".rgba"]) atomically:NO];
    CGDataProviderRef bytes = CGDataProviderCreateWithCFData((__bridge CFDataRef)[self->_rgba copy]);
    CGColorSpaceRef rgb = CGColorSpaceCreateDeviceRGB();
    CGImageRef image = CGImageCreate(w, h, 8, 32, w * 4, rgb, (CGBitmapInfo)kCGImageAlphaNoneSkipLast, bytes, NULL, false,
                                     kCGRenderingIntentDefault);
    CGColorSpaceRelease(rgb);
    CGDataProviderRelease(bytes);
    dispatch_async(dispatch_get_main_queue(), ^{
      shown.image = [UIImage imageWithCGImage:image scale:UIScreen.mainScreen.scale orientation:UIImageOrientationUp];
      CGImageRelease(image);
      resolve(answer);
    });
  });
}

RCT_EXPORT_METHOD(write : (NSString *)name text : (NSString *)text resolve : (RCTPromiseResolveBlock)resolve reject : (RCTPromiseRejectBlock)
                      reject) {
  dispatch_async(_calls, ^{
    [text writeToFile:files(name) atomically:YES encoding:NSUTF8StringEncoding error:nil];
    resolve(nil);
  });
}

RCT_EXPORT_METHOD(exists : (NSString *)name resolve : (RCTPromiseResolveBlock)resolve reject : (RCTPromiseRejectBlock)reject) {
  resolve(@([[NSFileManager defaultManager] fileExistsAtPath:files(name)]));
}

// The frame view's rectangle in screen pixels, for the runner's screenshot.
RCT_EXPORT_METHOD(viewRect : (RCTPromiseResolveBlock)resolve reject : (RCTPromiseRejectBlock)reject) {
  dispatch_async(dispatch_get_main_queue(), ^{
    UIImageView *view = shown;
    if (!view) return resolve(@"null");
    CGRect r = [view convertRect:view.bounds toView:nil];
    CGFloat s = UIScreen.mainScreen.scale;
    resolve([NSString stringWithFormat:@"{\"x\":%.0f,\"y\":%.0f,\"width\":%.0f,\"height\":%.0f}", r.origin.x * s, r.origin.y * s,
                                       r.size.width * s, r.size.height * s]);
  });
}

@end

@interface FrameViewManager : RCTViewManager
@end

@implementation FrameViewManager

RCT_EXPORT_MODULE()

- (UIView *)view {
  UIImageView *view = [UIImageView new];
  view.contentMode = UIViewContentModeCenter;
  view.backgroundColor = UIColor.blackColor;
  shown = view;
  return view;
}

@end
