/* One network cut, the same act in every arm: both device clocks just before and after CMD, one line appended to LOG
 * as `before_monotonic_ns before_realtime_ns after_monotonic_ns after_realtime_ns exit`.
 * docs/native/evidence/reconnect-after-a-loss.md §8
 *
 *   cut LOG AT_REALTIME_MS|now CMD [ARG...]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static long long ns(clockid_t clock) {
  struct timespec t;
  clock_gettime(clock, &t);
  return t.tv_sec * 1000000000LL + t.tv_nsec;
}

int main(int argc, char **argv) {
  if (argc < 4) {
    fprintf(stderr, "cut LOG AT_REALTIME_MS|now CMD [ARG...]\n");
    return 2;
  }
  if (strcmp(argv[2], "now") != 0) {
    long long at = atoll(argv[2]);
    struct timespec t = {at / 1000, (at % 1000) * 1000000};
    while (clock_nanosleep(CLOCK_REALTIME, TIMER_ABSTIME, &t, NULL) != 0) {
    }
  }
  long long mono = ns(CLOCK_MONOTONIC), real = ns(CLOCK_REALTIME);
  pid_t child = fork();
  if (child == 0) {
    execvp(argv[3], argv + 3);
    _exit(127);
  }
  int status = 0;
  waitpid(child, &status, 0);
  long long mono_after = ns(CLOCK_MONOTONIC), real_after = ns(CLOCK_REALTIME);
  int code = WIFEXITED(status) ? WEXITSTATUS(status) : 128;
  FILE *log = fopen(argv[1], "a");
  if (!log) return 3;
  fprintf(log, "%lld %lld %lld %lld %d\n", mono, real, mono_after, real_after, code);
  fclose(log);
  return code;
}
