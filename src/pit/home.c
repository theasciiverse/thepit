#include "home.h"

#include <errno.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifdef _WIN32
#include <direct.h>
#include <windows.h>
#define change_dir(path) _chdir(path)
#define make_dir(path) _mkdir(path)
#elif defined(__DOS__)
#include <direct.h>
#define change_dir(path) chdir(path)
#define make_dir(path) mkdir(path)
#else
#include <signal.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <unistd.h>
#define change_dir(path) chdir(path)
#define make_dir(path) mkdir(path, 0755)
#endif
#ifdef __APPLE__
#include <mach-o/dyld.h>
#endif

enum { HOME_PATH = 1024, HOME_COLUMNS = 80, HOME_ROWS = 24 };

bool pit417_home;
static char data_dir[HOME_PATH];

static bool program_path(char *path, size_t size, const char *program)
{
#if defined(_WIN32)
    (void)program;
    DWORD length = GetModuleFileNameA(NULL, path, (DWORD)size);
    return length > 0 && length < size;
#elif defined(__APPLE__)
    (void)program;
    char raw[HOME_PATH], *real;
    uint32_t length = sizeof raw;
    if (_NSGetExecutablePath(raw, &length) != 0 || !(real = realpath(raw, NULL)))
        return false;
    snprintf(path, size, "%s", real);
    free(real);
    return true;
#elif defined(__linux__)
    (void)program;
    ssize_t length = readlink("/proc/self/exe", path, size - 1);
    if (length <= 0)
        return false;
    path[length] = '\0';
    return true;
#else
    snprintf(path, size, "%s", program);
    return true;
#endif
}

static bool has_file(const char *directory, const char *name)
{
    char path[HOME_PATH + 32];
    snprintf(path, sizeof path, "%s/%s", directory, name);
    FILE *file = fopen(path, "rb");
    if (file)
        fclose(file);
    return file != NULL;
}

/* data/ beside the program, or further up in a build tree. */
static bool find_data(const char *program)
{
    static const char *const places[] = {"data", "../data", "../../data"};
    char path[HOME_PATH];
    if (!program_path(path, sizeof path, program))
        return false;
    char *slash = strrchr(path, '/');
#ifdef _WIN32
    char *backslash = strrchr(path, '\\');
    if (!slash || (backslash && backslash > slash))
        slash = backslash;
#endif
    if (!slash || strlen(path) + 16 > sizeof data_dir)
        return false;
    *slash = '\0';
    for (unsigned i = 0; i < sizeof places / sizeof places[0]; ++i) {
        snprintf(data_dir, sizeof data_dir, "%.1000s/%s", path, places[i]);
        if (has_file(data_dir, "PIT.MNU"))
            return true;
    }
    return false;
}

static const char *setting(const char *name)
{
    const char *value = getenv(name);
    return value && *value && strlen(value) < HOME_PATH - 64 ? value : NULL;
}

/* $XDG_STATE_HOME/thepit, else %LOCALAPPDATA%\thepit on Windows and
 * ~/.local/state/thepit elsewhere. */
static bool enter_state_dir(void)
{
    char path[HOME_PATH], part[HOME_PATH];
    const char *base = setting("XDG_STATE_HOME");
    if (base)
        snprintf(path, sizeof path, "%s/thepit", base);
#ifdef _WIN32
    else if ((base = setting("LOCALAPPDATA")) != NULL)
        snprintf(path, sizeof path, "%s/thepit", base);
#else
    else if ((base = setting("HOME")) != NULL)
        snprintf(path, sizeof path, "%s/.local/state/thepit", base);
#endif
    else
        return false;
    for (size_t i = 0; path[i]; ++i) {
        if (i && (path[i] == '/' || path[i] == '\\')) {
            part[i] = '\0';
            make_dir(part);
        }
        part[i] = path[i];
        part[i + 1] = '\0';
    }
    make_dir(part);
    if (change_dir(path) != 0)
        return false;
    make_dir("BATTLE");
    return true;
}

/* The header counts the players, so it is the one stock file that changes. */
static bool seed_header(void)
{
    static const char name[] = "PITDAT.DAT", staged[] = "PITDAT.NEW";
    if (has_file(".", name))
        return true;
    char bytes[256];
    FILE *from = pit417_home_open(NULL, name, "rb");
    if (!from)
        return false;
    size_t size = fread(bytes, 1, sizeof bytes, from);
    fclose(from);
    FILE *to = fopen(staged, "wb");
    if (!to)
        return false;
    bool ok = size > 0 && fwrite(bytes, 1, size, to) == size;
    ok = fclose(to) == 0 && ok;
    return ok && rename(staged, name) == 0;
}

const char *pit417_home_begin(const char *program)
{
    if (!find_data(program))
        return "The PIT cannot find its data folder, which belongs beside the program.";
#if !defined(_WIN32) && !defined(__DOS__)
    struct winsize size;
    if (!isatty(STDIN_FILENO) || !isatty(STDOUT_FILENO))
        return "The PIT is played in a terminal.";
    if (ioctl(STDOUT_FILENO, TIOCGWINSZ, &size) == 0 && size.ws_col
        && (size.ws_col < HOME_COLUMNS || size.ws_row < HOME_ROWS))
        return "The PIT needs a terminal of at least 80 columns and 24 rows.";
#endif
    if (!enter_state_dir() || !seed_header())
        return "The PIT cannot write its state folder.";
    pit417_home = true;
    pit417_home_log("data", data_dir);
    return NULL;
}

FILE *pit417_home_open(const char *directory, const char *name, const char *mode)
{
    if (!data_dir[0] || strcmp(mode, "rb") != 0)
        return NULL;
    char path[HOME_PATH + 32];
    snprintf(path, sizeof path, "%s/%s%s%.12s", data_dir, directory ? directory : "",
        directory ? "/" : "", name);
    return fopen(path, "rb");
}

#if defined(_WIN32) || defined(__DOS__)
void pit417_home_terminal(void)
{
}

bool pit417_home_resized(void)
{
    return false;
}
#else
static volatile sig_atomic_t resized;

static void note_resize(int number)
{
    (void)number;
    resized = 1;
}

/* Close like a lost terminal: the player is saved and the screen restored. */
static void close_down(int number)
{
    (void)number;
    kill(getpid(), SIGHUP);
}

static void put(const char *text)
{
    size_t length = strlen(text);
    while (length) {
        ssize_t sent = write(STDOUT_FILENO, text, length);
        if (sent <= 0)
            break;
        text += sent;
        length -= (size_t)sent;
    }
}

static void leave_terminal(void)
{
    fflush(stdout);
    put("\033[0m\033[?25h\033[?1049l");
}

void pit417_home_terminal(void)
{
    struct sigaction action;
    memset(&action, 0, sizeof action);
    action.sa_handler = note_resize;
    sigemptyset(&action.sa_mask);
    action.sa_flags = SA_RESTART;
    sigaction(SIGWINCH, &action, NULL);
    action.sa_handler = close_down;
    sigaction(SIGTERM, &action, NULL);
    put("\033[?1049h\033[0m\033[2J\033[H");
    atexit(leave_terminal);
}

bool pit417_home_resized(void)
{
    bool result = resized != 0;
    resized = 0;
    return result;
}
#endif

/* 0 off, 1 info, 2 debug */
static int log_level(void)
{
    static int level = -1;
    if (level < 0) {
        const char *value = getenv("LOG_LEVEL");
        level = !value ? 0 : !strcmp(value, "info") ? 1
            : !strcmp(value, "debug") || !strcmp(value, "trace") ? 2 : 0;
    }
    return level;
}

static void log_line(const char *kind, const char *text)
{
    char stamp[32];
    time_t now = time(NULL);
    strftime(stamp, sizeof stamp, "%Y-%m-%dT%H:%M:%S", localtime(&now));
    fprintf(stderr, "%s %s %s\n", stamp, kind, text);
    fflush(stderr);
}

void pit417_home_log(const char *kind, const char *text)
{
    if (pit417_home && log_level() >= 1)
        log_line(kind, text);
}

void pit417_home_log_key(int key)
{
    char text[16];
    if (!pit417_home || log_level() < 2)
        return;
    snprintf(text, sizeof text, key > 32 && key < 127 ? "%d %c" : "%d", key, key);
    log_line("key", text);
}
