// The C calls of lab/app-painter/src/lib.rs; every string returned is JSON, freed by app_painter_free.
#include <stdbool.h>
#include <stdint.h>

typedef struct App App;

App *app_painter_open(void *layer, uint32_t width, uint32_t height, double scale, const char *url, const char *cert,
                      const char *metadata, char **error);
char *app_painter_show(App *app, uint32_t index);
char *app_painter_state(App *app);
bool app_painter_save(App *app, const char *path);
void app_painter_free(char *s);
char *app_painter_message(App *app, const char *message);
char *app_painter_poll(App *app);
char *app_painter_active(App *app, bool active);
char *app_painter_whole_state(App *app);
char *app_painter_attach(App *app, void *layer, uint32_t width, uint32_t height);
