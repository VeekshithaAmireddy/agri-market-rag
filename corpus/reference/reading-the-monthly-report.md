# How to read the monthly market report

## What each report covers

Every report is one scope and one month. The scope is either a single state or "All India".
The report is built by taking every daily mandi record for that scope and month, grouping by
commodity, and computing an average modal price weighted by how many records each commodity had.

## Headline numbers

- **Records in this market-month**: one record is one market, one commodity, one variety on one
  day. A month with 60,000 records means roughly 2,000 market-days of trading.
- **Markets reporting**: the number of distinct mandis that appear at least once in the month.
- **Commodities traded**: the number of distinct commodities, ignoring variety and grade.
- **Average modal price**: the record-weighted average of the modal price across all commodities.
  It is dominated by vegetables and cereals because those trade in the most markets, so read it
  as a general price level, not as a cost of living index.
- **Average price spread**: the record-weighted average spread, as a share of the modal price.

## The ranked tables

- **Highest-priced commodities** only ranks commodities traded in at least three markets that
  month. A commodity traded in a single mandi on a single day is noise in a national ranking.
- **Month-on-month increases and falls** only rank commodities with at least twenty records in
  the month, for the same reason: a handful of trades can produce a huge percentage move.
- **Widest price spreads** ranks commodities with at least three markets, using the average
  spread across the month.

## Month-on-month change

Month-on-month change compares this month's average modal price with the previous month's
average modal price for the same commodity. The first month in a run has no previous month, so
the change column is empty. A change of +10% means the average modal price rose by a tenth
between the two months.

## What the report does not tell you

The report describes recorded wholesale trades. It does not include the volume that arrived,
transport cost, retail prices, or any price agreed outside a reporting mandi. It also does not
carry minimum support price information.
