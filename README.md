Pull trailing 12 months of CPI data (Consumer Price Index for All Urban Consumers: Food at Home in U.S. City Average; series index CUUR0000SAF11)
Index 1982-1984=100
Not Seasonally Adjusted
Calculated by the STL Fed: https://fred.stlouisfed.org/series/CUUR0000SAF11

## LOGS
Logs were set at the 'cron' level. They are stored in the project folder: /lcalleja/fred_cpi_import/logs
Output should go to /logs/cron.out

## Inflation theory
The percent growth rate in the price index is what economists call inflation.

adjusted value formula: Nominal dollars/index

This index has a 100 at its base year, hence the forumla above should be multiplied by 100. The "base" in this case, is actually a 3 year range from 1982-1984. The base is actually an average of the 36 monthly values from January 1982 through December 1984. Individual months in the base period sit above or below 100, and the average of the whole window is set to 100. So "100" is a reference level for the three-year window, not a point in time.

To get current dollars:
You can use the CPI to calculate the current value of a past dollar amount. Multiply the past, or original, dollar amount by the current CPI and divide it by the past CPI (when the original dollar amount was recorded). The formula is:

Dollars in the past x (current CPI)/(historical CPI)

The Consumer Price Index (CPI) is created from a series of interrelated surveys. The CPI requires

    a geographic sample, which is a set of areas where prices will be collected;
    a survey of consumer expenditures to create and appropriately weight a market basket of goods and services to be priced and to create a sample of outlets in which prices are collected; and
    samples of prices for commodities, services, and housing.

Index values methodology:
https://www.bls.gov/opub/hom/cpi/calculation.htm

Parameters:
(documentation: https://fred.stlouisfed.org/docs/api/fred/series_observations.html)
api_key: stored in /secrets
file_type: typically select json
series_id: hard coded to CUUR0000SAF11
realtime_start: The start of the real-time period; this indicates when the values were last validated; ostensibly vales can be revised, and in this case, this variable will indicate that
realtime_end
limit
offset
sort_order: One of the following strings: 'asc', 'desc'.
observation_start: The start of the observation period; this is the date of the observation (actual data)
observation_end
units: One of the following values: 'lin', 'chg', 'ch1', 'pch', 'pc1', 'pca', 'cch', 'cca', 'log' ('lin' = levels)
frequency
aggregation_method: don't want this
output_type
vintage_dates

RESPONSE VALUE
A json having keys:
['realtime_start', 'realtime_end', 'observation_start', 'observation_end', 'units', 'output_type', 'file_type', 'order_by', 'sort_order', 'count', 'offset', 'limit', 'observations']
Thus far, all columns are metadata except for "observations", which I can pull into a pd.DataFrame
columns from response json:
- realtime_start (arguably unneeded)
- realtime_end (arguably unneeded)
- date	
- value

Oddity to keep in mind: sometimes index values are null (ex. October 2025); I'll need to copy the last value for those cases. I'll keep it simple and copy the very preceeding month instead of last month with a value.