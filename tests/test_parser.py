import unittest

from fl_healthcharts_methodology.parser import parse_profile_table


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


if __name__ == "__main__":
    unittest.main()
