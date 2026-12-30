# Commodity categories used in the reports

## Why categories exist

Agmarknet lists over 150 commodities with regional spellings, so a category column makes the
data readable. The mapping in this corpus is a keyword lookup built once and stored in the
pipeline's reference folder; a commodity the lookup does not recognise falls into "other"
rather than being dropped.

## The categories

- **Cereals**: paddy, rice, wheat, maize, jowar, bajra, ragi, barley and other grains, plus
  milled products such as maida.
- **Pulses**: gram, arhar, moong, urad, masur, lentils, cowpea and other dry legumes.
- **Oilseeds**: groundnut, mustard, soybean, sunflower, sesamum, castor, copra, linseed and
  other seeds grown for oil, plus oil cake.
- **Spices**: chilli, turmeric, ginger, garlic, coriander, cumin, pepper, cardamom, clove,
  tamarind and other flavouring crops.
- **Plantation**: coconut, arecanut, cashew, coffee, tea, rubber, cocoa and betel leaves.
- **Fibre**: cotton, jute, hemp, silk and wool.
- **Fruits**: apple, banana, mango, citrus, grapes, papaya, guava, pomegranate, melons and
  other fruit crops.
- **Vegetables**: potato, tomato, onion, brinjal, cabbage, cauliflower, gourds, leafy greens
  and other fresh vegetables.
- **Livestock and dairy**: milk, ghee, eggs, meat, fish and honey.
- **Other**: sugar, jaggery, tobacco, wood and anything the lookup does not classify.

## Caveats

Some commodities sit awkwardly in one bucket. Guar is classified as a pulse here although it is
grown mainly for gum. Coconut is a plantation crop while copra, its dried kernel, is counted
with oilseeds. The categories are a reading aid, not an official classification.
