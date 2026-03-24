# AI Menu Ranking Flowchart (Mermaid)

## Main Flow (similar style to your board)

```mermaid
flowchart LR
  %% Start and entry
  N1([Start])
  N2[Manager Login]
  N3[Open Manager Dashboard]
  N4[Open "AI Menu Ranking" section]
  N5[Trigger ranking\n("Generate Ranking" / auto-load)]
  N6[Prepare input payload\nrestaurant_id, customer_id, item_ids\n(currently hardcoded in frontend)]

  %% Restaurant lane
  N7[POST /api/ai/menu-ranking/restaurant-score]
  D1{Restaurant API success?}
  N8[Compute Restaurant Score\n(Profitability + Inventory + Seasonal)]
  N9[Return restaurant scores]

  %% Customer lane
  N10[POST /api/ai/menu-ranking/customer-score]
  D2{Customer API success?}
  N11[Compute Customer Score\n(Past Orders + Recency + Semantic)]
  N12[Return customer scores]

  %% Final lane
  N13[POST /api/ai/menu-ranking/final]
  D3{Final API success?}
  N14[Compute Final Score + Sort Descending\n(recomputes R and C internally)\n0.6 × Restaurant + 0.4 × Customer]
  N15[Return ranked list]
  N16[Display Final Ranking Panel]
  N17([End])

  %% Error/retry
  E1[Show error message]
  W1[User clicks "Generate Ranking" again]

  %% Optional data sources (to match architecture intent)
  DS1[(Profitability Data)]
  DS2[(Inventory Status)]
  DS3[(Weather / Time / Season / Festivals)]
  DS4[(Past Orders)]
  DS5[(Recent Preferences)]
  DS6[(Semantic Similarity Signals)]

  %% Main connections
  N1 --> N2 --> N3 --> N4 --> N5 --> N6 --> N7 --> D1

  D1 -- Yes --> N8 --> N9 --> N10
  D1 -- No --> E1

  N10 --> D2
  D2 -- Yes --> N11 --> N12 --> N13
  D2 -- No --> E1

  N13 --> D3
  D3 -- Yes --> N14 --> N15 --> N16 --> N17
  D3 -- No --> E1

  %% Retry loop
  E1 --> W1 --> N5

  %% Data source connections
  DS1 --> N8
  DS2 --> N8
  DS3 --> N8
  DS4 --> N11
  DS5 --> N11
  DS6 --> N11
```

## Node Shape Guide

- **Oval**: `N1`, `N17` (Start/End)
- **Rectangle**: `N2`, `N3`, `N4`, `N5`, `N6`, `N7`, `N8`, `N9`, `N10`, `N11`, `N12`, `N13`, `N14`, `N15`, `N16`, `E1`
- **Diamond**: `D1`, `D2`, `D3` (Success/Failure checks)
- **Cylinder (data store)**: `DS1` to `DS6`

## FastAPI Endpoints in this flow

- `POST /api/ai/menu-ranking/restaurant-score`
- `POST /api/ai/menu-ranking/customer-score`
- `POST /api/ai/menu-ranking/final`

## Accuracy Notes (based on current implementation)

- The frontend currently sends fixed demo IDs (`restaurantId`, `customerId`, `itemIds`) when loading rankings.
- The final endpoint currently recalculates restaurant and customer scores internally before combining them.
- Restaurant and customer scoring factors are mock logic right now (hash-based simulation), not production DB/ML signals yet.
