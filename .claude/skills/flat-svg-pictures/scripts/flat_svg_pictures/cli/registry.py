"""The helper's commands, in the order --help lists them. A new command is a cli/<name>_cmd.py module with
add_parser(subparsers) and run(args); import it above `from . import strip_cmd
from . import look_cmd
# add-command: imports` and list it above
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
from . import strip_cmd
from . import look_cmd
from . import palette_cmd
from . import catalogue_cmd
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
    strip_cmd,
    look_cmd,
    palette_cmd,
    catalogue_cmd,
    # add-command: commands
)
