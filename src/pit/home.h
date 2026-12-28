#ifndef PIT417_HOME_H
#define PIT417_HOME_H

#include <stdbool.h>
#include <stdio.h>

/* Home play (Asciiverse): PIT started without arguments runs a local text
 * game. Stock files are read from the data folder beside the program, and
 * players, logs and battles live in the state folder, the working directory. */
extern bool pit417_home;

/* NULL, or what is wrong. */
const char *pit417_home_begin(const char *program);

/* A stock file for reading, or NULL. */
FILE *pit417_home_open(const char *directory, const char *name, const char *mode);

/* Take over the terminal. It is given back when the program exits. */
void pit417_home_terminal(void);

/* True once after each change of the terminal's size. */
bool pit417_home_resized(void);

/* Session log on stderr: LOG_LEVEL=info or debug, else nothing. */
void pit417_home_log(const char *kind, const char *text);
void pit417_home_log_key(int key);

#endif
