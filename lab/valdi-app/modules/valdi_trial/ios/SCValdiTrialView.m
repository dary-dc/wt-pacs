#import "SCValdiTrialView.h"
#import "SCValdiTrialCore.h"

#import <QuartzCore/CAMetalLayer.h>
#import "valdi/ios/SCValdiAttributesBinder.h"

static void note(NSString *event, NSDictionary *fields)
{
    NSMutableDictionary *detail = [fields mutableCopy];
    detail[@"on"] = NSThread.isMainThread ? @"main" : (NSThread.currentThread.name ?: @"other");
    NSData *json = [NSJSONSerialization dataWithJSONObject:detail options:0 error:nil];
    valdi_trial_note(event.UTF8String, [[NSString alloc] initWithData:json encoding:NSUTF8StringEncoding].UTF8String);
}

@implementation SCValdiTrialView {
    BOOL _attached;
    NSInteger _slice;
    BOOL _landscape;
}

+ (Class)layerClass
{
    return [CAMetalLayer class];
}

- (instancetype)initWithFrame:(CGRect)frame
{
    self = [super initWithFrame:frame];
    if (self) {
        NSString *dir = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES).firstObject
            stringByAppendingPathComponent:@"trial"];
        valdi_trial_open(dir.UTF8String);
        self.multipleTouchEnabled = YES;
        note(@"view created", @{@"view" : @((uintptr_t)self)});
    }
    return self;
}

- (void)dealloc
{
    note(@"view freed", @{@"view" : @((uintptr_t)self)});
}

- (BOOL)willEnqueueIntoValdiPool
{
    return NO;
}

- (CGSize)drawableSize
{
    CGFloat scale = self.window.screen.scale ?: UIScreen.mainScreen.scale;
    return CGSizeMake(round(self.bounds.size.width * scale), round(self.bounds.size.height * scale));
}

- (void)layoutSubviews
{
    [super layoutSubviews];
    if (!self.window || self.bounds.size.width < 1) {
        return;
    }
    CAMetalLayer *layer = (CAMetalLayer *)self.layer;
    layer.contentsScale = self.window.screen.scale;
    CGSize size = [self drawableSize];
    CGRect onScreen = [self convertRect:self.bounds toView:nil];
    note(@"layout", @{@"width" : @(size.width), @"height" : @(size.height), @"screenX" : @(onScreen.origin.x), @"screenY" : @(onScreen.origin.y),
                      @"screenWidth" : @(onScreen.size.width), @"screenHeight" : @(onScreen.size.height)});
    if (_attached) {
        valdi_trial_resize(size.width, size.height);
    } else {
        // SAFETY: the layer lives as long as this view; detach runs before the view leaves its window.
        valdi_trial_attach_layer((__bridge void *)layer, size.width, size.height);
        _attached = YES;
    }
    valdi_trial_show((uint32_t)_slice);
}

- (void)didMoveToWindow
{
    [super didMoveToWindow];
    note(self.window ? @"view in window" : @"view out of window", @{@"view" : @((uintptr_t)self)});
    if (!self.window && _attached) {
        valdi_trial_detach();
        _attached = NO;
    }
}

- (void)applySlice:(NSInteger)slice
{
    _slice = slice;
    note(@"slice applied", @{@"slice" : @(slice)});
    valdi_trial_show((uint32_t)slice);
}

- (void)applyLandscape:(BOOL)landscape
{
    if (landscape == _landscape) {
        return;
    }
    _landscape = landscape;
    note(@"orientation asked", @{@"landscape" : @(landscape)});
    if (@available(iOS 16.0, *)) {
        UIInterfaceOrientationMask mask = landscape ? UIInterfaceOrientationMaskLandscapeRight : UIInterfaceOrientationMaskPortrait;
        UIWindowSceneGeometryPreferencesIOS *preferences = [[UIWindowSceneGeometryPreferencesIOS alloc] initWithInterfaceOrientations:mask];
        [self.window.windowScene requestGeometryUpdateWithPreferences:preferences
                                                         errorHandler:^(NSError *error) {
                                                             note(@"orientation refused", @{@"error" : error.localizedDescription ?: @""});
                                                         }];
    }
}

- (void)noteTouches:(NSSet<UITouch *> *)touches event:(UIEvent *)event phase:(NSString *)phase
{
    CGPoint at = [touches.anyObject locationInView:self];
    note(@"touch", @{@"phase" : phase, @"pointers" : @(event.allTouches.count), @"x" : @(at.x), @"y" : @(at.y)});
}

- (void)touchesBegan:(NSSet<UITouch *> *)touches withEvent:(UIEvent *)event
{
    [self noteTouches:touches event:event phase:@"began"];
}

- (void)touchesEnded:(NSSet<UITouch *> *)touches withEvent:(UIEvent *)event
{
    [self noteTouches:touches event:event phase:@"ended"];
}

- (void)touchesCancelled:(NSSet<UITouch *> *)touches withEvent:(UIEvent *)event
{
    [self noteTouches:touches event:event phase:@"cancelled"];
}

+ (void)bindAttributes:(id<SCValdiAttributesBinderProtocol>)attributesBinder
{
    [attributesBinder bindAttribute:@"slice"
        invalidateLayoutOnChange:NO
        withIntBlock:^BOOL(SCValdiTrialView *view, NSInteger value, id<SCValdiAnimatorProtocol> animator) {
            [view applySlice:value];
            return YES;
        }
        resetBlock:^(SCValdiTrialView *view, id<SCValdiAnimatorProtocol> animator) {
            [view applySlice:0];
        }];
    [attributesBinder bindAttribute:@"landscape"
        invalidateLayoutOnChange:NO
        withBoolBlock:^BOOL(SCValdiTrialView *view, BOOL value, id<SCValdiAnimatorProtocol> animator) {
            [view applyLandscape:value];
            return YES;
        }
        resetBlock:^(SCValdiTrialView *view, id<SCValdiAnimatorProtocol> animator) {
            [view applyLandscape:NO];
        }];
}

@end
