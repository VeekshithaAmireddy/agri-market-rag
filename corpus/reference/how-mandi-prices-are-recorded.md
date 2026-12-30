# How mandi prices are recorded

## What a mandi is

A mandi is a wholesale market where farmers bring produce and licensed traders bid for it.
Most mandis in India are run by an Agricultural Produce Market Committee (APMC), a state body
that licenses traders, sets the market fee and records the day's trades. The same crop can be
sold in many mandis on the same day at different prices, because transport cost, local supply
and the number of active buyers differ from market to market.

## The three prices reported every day

Each mandi reports three prices for each commodity, variety and grade it traded:

- **Minimum price**: the lowest price at which any trade in that commodity was recorded that day.
- **Maximum price**: the highest price at which any trade was recorded that day.
- **Modal price**: the price at which the largest number of trades happened. This is the price
  usually quoted as "the price" for the day, because it reflects where most of the volume
  changed hands rather than the extremes.

All three are quoted in rupees per quintal. One quintal is 100 kilograms.

## Why the modal price is not an average

The minimum and maximum are single observations, not a range that most trades fall inside.
A handful of lots at the start of the day, or one buyer paying over the odds at the end, can
move them. The modal price is far more stable and is the right number to use when comparing
one market or one month with another.

## The spread

The spread is the gap between the maximum and minimum price, expressed as a share of the modal
price. A narrow spread means buyers broadly agreed on the value of the crop that day. A wide
spread means the same commodity sold at very different prices, which usually points to
differences in quality, variety or lot size inside the same reported line, or to very thin
trading.

## Variety and grade

Agmarknet separates each commodity into varieties (for example MTU-1001 paddy versus Paddy
Common) and grades (for example FAQ, FAQ-Local, Local). Prices are only comparable within a
variety and grade. A report that averages across varieties is comparing different products.
The pipeline in this corpus keeps variety in the natural key and does not carry grade in every
extract, so treat cross-variety averages as indicative.
