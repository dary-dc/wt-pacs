"""deploy/nginx/wt-pacs.conf.template's `$visit_kept`, read from the template and matched as nginx's map does: the first regex that matches."""
import re
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "nginx" / "wt-pacs.conf.template"


def visit_kept(source: str) -> str:
    block = re.search(r'map "\$request_method \$status\|\$request_body" \$visit_kept \{\n(.*?)\n\}', TEMPLATE.read_text(), re.S).group(1)
    default = None
    for line in block.splitlines():
        m = re.fullmatch(r'\s*"~(.*)"\s+(\S+);', line)
        if m:
            if re.search(m.group(1).replace('\\"', '"'), source):
                return m.group(2)
        else:
            default = re.fullmatch(r"\s*default\s+(\S+);", line).group(1)
    return default


class VisitKept(unittest.TestCase):
    def test_reports_of_schemas_1_to_6_kept(self):
        """A report of schema 1 to 6 answered 204 is kept; schema 7, another answer, a GET or a control byte is not."""
        for schema in (1, 2, 3, 4, 5, 6):
            self.assertEqual(visit_kept('POST 204|{"schema":%d,"visit":"v"}' % schema), "1", schema)
        for source in ('POST 204|{"schema":7,"visit":"v"}', 'POST 429|{"schema":4,"visit":"v"}', 'GET 204|{"schema":4,"visit":"v"}',
                       'POST 204|{"schema":4,"visit":"\x01"}', 'POST 204|{"visit":"v","schema":4}'):
            self.assertEqual(visit_kept(source), "0", source)

    def test_an_automated_visit_is_not_kept_a_teams_is(self):
        """Schemas 4 to 6 say who the visit is from, right after the schema: an automated run's is not kept, a user's and the team's are."""
        self.assertEqual(visit_kept('POST 204|{"schema":4,"from":"automated","visit":"v"}'), "0")
        self.assertEqual(visit_kept('POST 204|{"schema":5,"from":"automated","visit":"v"}'), "0")
        self.assertEqual(visit_kept('POST 204|{"schema":6,"from":"automated","visit":"v"}'), "0")
        self.assertEqual(visit_kept('POST 204|{"schema":5,"from":"user","visit":"v"}'), "1")
        self.assertEqual(visit_kept('POST 204|{"schema":6,"from":"user","visit":"v"}'), "1")
        self.assertEqual(visit_kept('POST 204|{"schema":4,"from":"team","visit":"v"}'), "1")
        self.assertEqual(visit_kept('POST 204|{"schema":4,"from":"user","visit":"v","note":"\\"from\\":\\"automated\\","}'), "1")


if __name__ == "__main__":
    unittest.main()
