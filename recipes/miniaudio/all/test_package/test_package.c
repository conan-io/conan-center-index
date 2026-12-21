// With the package in header-only mode, this will embed the implementation of
// miniaudio in this file.
// In lib mode, this will be ignored because we use the stripped version of
// miniaudio.h that only contains definitions.
#define MINIAUDIO_IMPLEMENTATION
#include <miniaudio.h>

#include <stdio.h>

int main(void) {
  printf("miniaudio version: %s\n", ma_version_string());
  return 0;
}
