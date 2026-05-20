import unittest
from unittest.mock import patch

from fl_healthcharts_methodology.fetch import build_report_url
from fl_healthcharts_methodology.parser import parse_profile_table
from fl_healthcharts_methodology.validation import compare_simple_average


class ParserTest(unittest.TestCase):
    def test_parse_profile_table_extracts_source_row(self):
        html = """
        <TABLE id="dtHealthStatusSummary">
          <TR Row="61">
            <TD id="colTitle_Row61"><a><SPAN id="lblTitle_Row61">Deaths From Suicide</SPAN></a></TD>
            <TD id="colDataYear_Row61"><SPAN id="lblDataYear_Row61">2019-21</SPAN></TD>
            <TD id="colRateType_Row61"><SPAN id="lblRateType_Row61">Per 100,000 population</SPAN></TD>
            <TD id="colQuartile_Row61"><SPAN>1st Quartile</SPAN></TD>
            <TD id="colCountyRate_Row61"><SPAN id="lblCountyRate_Row61">13.9</SPAN></TD>
            <TD id="colStateRate_Row61"><SPAN id="lblCountyRate_Row61">13.8</SPAN></TD>
          </TR>
        </TABLE>
        """

        rows = parse_profile_table(html)

        self.assertEqual(rows["Deaths From Suicide"].year, "2019-21")
        self.assertEqual(rows["Deaths From Suicide"].measure, "Per 100,000 population")
        self.assertEqual(rows["Deaths From Suicide"].county_rate, "13.9")
        self.assertEqual(rows["Deaths From Suicide"].state_rate, "13.8")


class AverageValidationTest(unittest.TestCase):
    def test_compare_simple_average_flags_match(self):
        check = compare_simple_average(["10%", "20%", "30%"], "20%")

        self.assertEqual(check.result, "MATCH")
        self.assertEqual(check.county_average, 20.0)

    def test_compare_simple_average_flags_difference(self):
        check = compare_simple_average(["17.5%", "20.5%", "22.7%"], "17.7%")

        self.assertEqual(check.result, "DIFF")
        self.assertGreater(check.difference, 0)


class FetchConfigurationTest(unittest.TestCase):
    def test_build_report_url_uses_configured_default_year(self):
        with patch.dict("os.environ", {"FL_HEALTHCHARTS_PROFILE_YEAR": "2022"}):
            url = build_report_url(2)

        self.assertIn("ddlCounty=2", url)
        self.assertIn("ddlYear=2022", url)

    def test_build_report_url_prefers_explicit_year(self):
        with patch.dict("os.environ", {"FL_HEALTHCHARTS_PROFILE_YEAR": "2022"}):
            url = build_report_url(2, year=2021)

        self.assertIn("ddlYear=2021", url)


if __name__ == "__main__":
    unittest.main()
