/* Private compatibility header for the POSIX spellings used by file(1). */
#pragma once

#include <io.h>
#include <process.h>
#include <fcntl.h>

#define R_OK 4
#define W_OK 2
#define F_OK 0
#define STDIN_FILENO 0
#define STDOUT_FILENO 1
#define STDERR_FILENO 2
#define pipe(fds) _pipe(fds, 4096, _O_BINARY | _O_NOINHERIT)

extern char *optarg;
extern int optind;
