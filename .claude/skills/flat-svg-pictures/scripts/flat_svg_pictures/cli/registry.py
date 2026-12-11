"""The helper's commands, in the order --help lists them. A new command is a cli/<name>_cmd.py module with
add_parser(subparsers) and run(args); import it above `# add-command: imports` and list it above
`# add-command: commands`."""
from . import doctor_cmd
from . import new_object_cmd
from . import lint_cmd
from . import scale_check_cmd
from . import timeline_cmd
from . import stroke_cmd
from . import sheet_cmd
from . import digest_cmd
from . import capture_cmd
from . import iso_cmd
from . import paper_cmd
# add-command: imports

COMMANDS = (
    doctor_cmd,
    new_object_cmd,
    lint_cmd,
    scale_check_cmd,
    timeline_cmd,
    stroke_cmd,
    sheet_cmd,
    digest_cmd,
    capture_cmd,
    iso_cmd,
    paper_cmd,
    # add-command: commands
)
