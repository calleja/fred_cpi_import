Pull trailing 12 months of CPI data (Consumer Price Index for All Urban Consumers: Food at Home in U.S. City Average; series index
CUUR0000SAF11)
Not Seasonally Adjusted.

Parameters:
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