"""Read a local review bundle through the Files port. Never store an approval."""

import json
import posixpath

from ..core import frame_review as rules
from ..core.errors import Refused
from ..port import files


def run(folder: str, write_draft: bool = False) -> rules.Verdict:
    store = files.use()
    record = posixpath.join(folder, rules.RECORD)
    if write_draft and store.exists(record):
        raise Refused('review.json already exists; keep the evidence and use a new folder for the next version')
    art = {name: store.read_bytes(posixpath.join(folder, name)) for name in rules.ARTIFACTS}
    if not write_draft:
        return rules.verify(rules.read(store.read_text(record)), art)
    draft = rules.draft(art)
    data = {'schema_version': 1, 'status': draft.status, 'reviewer': draft.reviewer,
            'note': draft.note, 'sha256': draft.sha256}
    store.write_text(record, json.dumps(data, indent=2) + '\n')
    return rules.Verdict(draft.status)
