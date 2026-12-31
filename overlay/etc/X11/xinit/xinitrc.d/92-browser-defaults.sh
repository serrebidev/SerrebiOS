#!/bin/sh
# Before the desktop starts, because a running browser overwrites its settings.
timeout 5 /usr/local/bin/serrebios-browser-defaults || :
