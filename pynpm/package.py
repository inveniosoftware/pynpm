# SPDX-FileCopyrightText: 2017 CERN.
# SPDX-FileCopyrightText: 2023 Rambaud Pierrick.
# SPDX-FileCopyrightText: 2025-2026 Graz University of Technology.
# SPDX-License-Identifier: BSD-3-Clause

"""Python interface to your NPM and package.json."""

from __future__ import absolute_import, print_function

import json
from functools import partial
from os.path import basename, dirname, join

from .utils import run_npm


class NPMPackage(object):
    """API to an NPM ``package.json``.

    :param filepath: Path to ``package.json`` or directory containing the file.
    :param npm_bin: Path to NPM binary. Defaults to ``npm``.
    :param commands: List of allowed NPM commands to invoke.
    :param shell: Run NPM in a shell. Defaults to ``False``.
    """

    def __init__(self, filepath, npm_bin="npm", commands=None, shell=False):
        """Initialize package."""
        self._commands = commands or [
            "build",
            "init",
            "install",
            "link",
            "run-script",
            "start",
            "stop",
            "test",
        ]
        self._package_json_path = filepath
        self._package_json_contents = None
        self._npm_bin = npm_bin
        self._shell = shell

    @property
    def package_json_path(self):
        """Get ``package.json`` file path."""
        if basename(self._package_json_path) != "package.json":
            return join(self._package_json_path, "package.json")
        return self._package_json_path

    @property
    def package_json(self):
        """Read ``package.json`` contents."""
        if self._package_json_contents is None:
            with open(self.package_json_path, "r") as fp:
                self._package_json_contents = json.load(fp)
        return self._package_json_contents

    def _run_npm(self, command, *args, **kwargs):
        """Run an NPM command.

        By default the call is blocking until NPM is finished and output
        is directed to stdout. If ``wait=False`` is passed to the method,
        you get a handle to the process (return value of ``subprocess.Popen``).
        Its output is sent to a pipe, so read it with ``communicate()`` or from
        ``stdout``. NPM never finishes if the pipe is full.

        :param command: NPM command to run.
        :param args: List of arguments.
        :param wait: Wait for NPM command to finish. By default ``True``.
        """
        return run_npm(
            dirname(self.package_json_path),
            command,
            npm_bin=self._npm_bin,
            args=args,
            shell=self._shell,
            **kwargs,
        )

    def __getattr__(self, name):
        """Run partial function for an NPM command."""
        name = name.replace("_", "-")
        if name in self._commands:
            return partial(self._run_npm, name)
        raise AttributeError("Invalid NPM command.")


class YarnPackage(NPMPackage):
    """Yarn package."""

    def __init__(self, filepath, yarn_bin="yarn", commands=None, shell=False):
        """Initialize package."""
        super(YarnPackage, self).__init__(
            filepath, npm_bin=yarn_bin, commands=commands or ["install"], shell=shell
        )


class PNPMPackage(NPMPackage):
    """API to a PNPM ``package.json``."""

    def __init__(self, filepath, npm_bin="pnpm", commands=None, shell=False):
        """Construct."""
        super().__init__(
            filepath=filepath, npm_bin=npm_bin, commands=commands, shell=shell
        )

    def _run_npm(self, command, *args, **kwargs):
        """Run a PNPM command.

        By default the call is blocking until PNPM is finished and output
        is directed to stdout. If ``wait=False`` is passed to the method,
        you get a handle to the process (return value of ``subprocess.Popen``).

        :param command: PNPM command to run.
        :param args: List of arguments.
        :param wait: Wait for PNPM command to finish.
        """
        if command == "install":
            args = ["--shamefully-hoist"]

        if command == "run-script":
            command = "run"

        return super()._run_npm(command, *args, **kwargs)
