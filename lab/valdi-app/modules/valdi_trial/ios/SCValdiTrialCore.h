#import <Foundation/Foundation.h>

// The Rust core's calls (lab/valdi-app/core/src/ios.rs); strings are NUL-terminated UTF-8, detail is JSON.
void valdi_trial_open(const char *dir);
void valdi_trial_note(const char *event, const char *detail);
void valdi_trial_attach_layer(void *layer, uint32_t width, uint32_t height);
void valdi_trial_resize(uint32_t width, uint32_t height);
void valdi_trial_show(uint32_t slice);
void valdi_trial_detach(void);
