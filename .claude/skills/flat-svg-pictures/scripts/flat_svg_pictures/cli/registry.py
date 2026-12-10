"""The helper's commands, in the order --help lists them. A new command is a cli/<name>_cmd.py module with
add_parser(subparsers) and run(args); import it above `# add-command: imports` and list it above
`# add-command: commands`."""
from . import doctor_cmd
# add-command: imports

COMMANDS = (
    doctor_cmd,
    # add-command: commands
)
