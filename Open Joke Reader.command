#!/bin/bash
# ============================================================================
# Open Joke Reader.command
# ----------------------------------------------------------------------------
# Double-click this file in Finder to start the local Joke Reader server and
# open it in your default web browser.
#
# To STOP the server, close this Terminal window (or press Ctrl-C inside it).
# The script kills the python server automatically on exit, so the port is
# always freed.
#
# This file is one of two equivalent launchers; the other is "Joke Reader.app",
# which uses a Dock icon as its stop handle instead of a Terminal window.
# Both auto-pick a free port between 8765 and 8775.
#
# First-time launch on macOS: Finder may refuse with "unidentified developer".
# Right-click the file once and choose "Open" -- macOS will remember and let
# you double-click it normally thereafter.
# ============================================================================

# Exit immediately if any command fails. Without this, a failure (for example
# being unable to cd into the vault) would silently continue and produce
# confusing later errors.
set -e

# ----------------------------------------------------------------------------
# Locate the vault root.
# ----------------------------------------------------------------------------
# "$0" is the path Finder used to invoke this script. `dirname` strips the
# filename, leaving the directory the script lives in -- that is the vault
# root, because this file is placed at the top of the vault. We then `cd`
# into it so all relative paths (like `tools/joke_reader_server.py`) resolve
# correctly no matter where the vault is located on disk.
cd "$(dirname "$0")"

# ----------------------------------------------------------------------------
# Find a free port to bind the server to.
# ----------------------------------------------------------------------------
# We try ports 8765 through 8775 (eleven candidates). `lsof -ti :PORT` lists
# the PIDs of any process LISTENING on that port; if nothing is listening,
# lsof exits with a non-zero status. We negate the check ( `! lsof ...` )
# so the loop stops at the first port that has no listener.
PORT_START=8765
PORT_END=8775
PORT=""
for candidate in $(seq "$PORT_START" "$PORT_END"); do
    if ! lsof -ti :"$candidate" >/dev/null 2>&1; then
        PORT="$candidate"
        break
    fi
done

# If we exhausted the range without finding a free port, bail out with a
# message and keep the Terminal window open so the user can read the error.
if [ -z "$PORT" ]; then
    echo "ERROR: no free port between $PORT_START and $PORT_END."
    echo "Something is already listening on every candidate port."
    echo ""
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
fi

# ----------------------------------------------------------------------------
# Start the python server in the background.
# ----------------------------------------------------------------------------
# The `&` runs it in the background so this script keeps executing. `$!`
# expands to the PID of the most recently backgrounded process, which we
# capture so we can kill it later.
python3 tools/joke_reader_server.py --port "$PORT" &
SERVER_PID=$!

# ----------------------------------------------------------------------------
# Install the stop handle.
# ----------------------------------------------------------------------------
# `trap '<cmd>' EXIT` runs the given command whenever the script exits, for
# any reason: normal end, Ctrl-C, closing the Terminal window, an error from
# `set -e`, anything. We use it to kill the server so the port is never left
# bound. `2>/dev/null` suppresses the "no such process" error if the server
# happens to have exited on its own already.
trap 'kill "$SERVER_PID" 2>/dev/null' EXIT

# ----------------------------------------------------------------------------
# Give the server a moment to bind before opening the browser.
# ----------------------------------------------------------------------------
# One second is comfortably more than the python server needs; without this
# delay the browser sometimes hits the URL before the server is listening
# and shows "could not connect".
sleep 1

# Use macOS's `open` to launch the URL in the user's default browser.
open "http://127.0.0.1:$PORT/"

# ----------------------------------------------------------------------------
# Tell the user what's happening and how to stop.
# ----------------------------------------------------------------------------
echo ""
echo "===================================================================="
echo "  Joke Reader running at: http://127.0.0.1:$PORT/"
echo ""
echo "  To STOP: close this Terminal window, or press Ctrl-C here."
echo "===================================================================="
echo ""

# ----------------------------------------------------------------------------
# Block until the server exits.
# ----------------------------------------------------------------------------
# `wait $PID` blocks this script until the given process ends. That keeps the
# Terminal window open and turns it into the visible stop handle. When the
# server is killed (by the trap when the window closes, or by Ctrl-C), `wait`
# returns and the script exits.
wait "$SERVER_PID"
