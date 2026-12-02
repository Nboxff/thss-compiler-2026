/* 32-bit SysY runtime for the GAS and MASM backends.
 *
 * This file intentionally includes no headers so that it can be compiled with
 * a plain "clang -m32 -c" even when the gcc-multilib development headers are
 * not installed.  It provides the same observable behaviour as sylib.c for the
 * integer subset of SysY.
 */

#ifdef _WIN32
#include <fcntl.h>
#include <io.h>

extern int sysy_main(void) __asm__("_bagel$entry");

int main(void) {
  // Preserve the Linux runtime's byte streams and eight-bit exit status.
  _setmode(0, _O_BINARY);
  _setmode(1, _O_BINARY);
  return (unsigned)sysy_main() & 255;
}
#endif

extern int printf(const char *format, ...);
extern int scanf(const char *format, ...);

int getint(void) {
  int value;
  scanf("%d", &value);
  return value;
}

int getch(void) {
  char value;
  scanf("%c", &value);
  return (int)value;
}

int getarray(int a[]) {
  int n;
  int i;
  scanf("%d", &n);
  for (i = 0; i < n; ++i) {
    scanf("%d", &a[i]);
  }
  return n;
}

void putint(int a) { printf("%d", a); }

void putch(int a) { printf("%c", a); }

void putarray(int n, int a[]) {
  int i;
  printf("%d:", n);
  for (i = 0; i < n; ++i) {
    printf(" %d", a[i]);
  }
  printf("\n");
}
