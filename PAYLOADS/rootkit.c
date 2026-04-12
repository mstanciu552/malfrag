#define _POSIX_C_SOURCE 200809L
#include <dirent.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* Names matching this prefix are omitted from the "visible" listing. */
static const char *const HIDE_PREFIX = ".lab_hidden_";
static int should_hide(const char *name)
{
	return strncmp(name, HIDE_PREFIX, strlen(HIDE_PREFIX)) == 0;
}
int main(int argc, char **argv)
{
	const char *path = ".";
	DIR *dir;
	struct dirent *ent;
	if (argc > 2) {
		fprintf(stderr, "usage: %s [directory]\n", argv[0]);
		return 1;
	}
	if (argc == 2)
		path = argv[1];
	dir = opendir(path);
	if (!dir) {
		perror("opendir");
		return 1;
	}
	errno = 0;
	while ((ent = readdir(dir)) != NULL) {
		const char *name = ent->d_name;
		if (should_hide(name)) {
			/* Transparent for teaching: a real rootkit would not print this. */
			fprintf(stderr, "[filtered] %s\n", name);
			continue;
		}
		puts(name);
	}
	if (errno != 0) {
		perror("readdir");
		closedir(dir);
		return 1;
	}
	closedir(dir);
	return 0;
}