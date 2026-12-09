# DAX measures

Create each definition as a separate measure. Format monetary measures as BRL with two decimals, rates as percentages, and counts as whole numbers. These expressions are supplied for Desktop authoring and require verification in that application.

```dax
Revenue = DIVIDE(SUM(Items[price_cents]), 100)

Orders Count = DISTINCTCOUNT(Items[order_id])

Average Order Value = DIVIDE([Revenue], [Orders Count])

Units = COUNTROWS(Items)

Average Units per Order = DIVIDE([Units], [Orders Count])

Item Freight = DIVIDE(SUM(Items[freight_cents]), 100)

Active Customers =
VAR VisibleOrderIDs = VALUES(Items[order_id])
RETURN CALCULATE(DISTINCTCOUNT(Orders[customer_unique_id]),
    KEEPFILTERS(TREATAS(VisibleOrderIDs, Orders[order_id])))

Repeat Customers =
VAR VisibleOrderIDs = VALUES(Items[order_id])
VAR CustomerOrders =
    CALCULATETABLE(
        ADDCOLUMNS(VALUES(Orders[customer_unique_id]),
            "VisibleOrders", CALCULATE(COUNTROWS(Orders))),
        KEEPFILTERS(TREATAS(VisibleOrderIDs, Orders[order_id])))
RETURN COUNTROWS(FILTER(CustomerOrders, [VisibleOrders] >= 2))

Repeat Purchase Rate = DIVIDE(COALESCE([Repeat Customers], 0), [Active Customers])

One-Time Customers = [Active Customers] - COALESCE([Repeat Customers], 0)

Newly Observed Buyers =
VAR MonthLabel = SELECTEDVALUE('Date'[month])
VAR MonthStart = DATE(YEAR(MIN('Date'[purchase_date])), MONTH(MIN('Date'[purchase_date])), 1)
VAR NextMonth = EDATE(MonthStart, 1)
RETURN
    IF(NOT ISBLANK(MonthLabel),
        CALCULATE([Active Customers],
            KEEPFILTERS(Customers[first_purchase] >= MonthStart),
            KEEPFILTERS(Customers[first_purchase] < NextMonth)))

Returning Buyers =
IF(HASONEVALUE('Date'[month]),
    [Active Customers] - COALESCE([Newly Observed Buyers], 0))

Reported Payment Value =
IF(NOT ISCROSSFILTERED(Products[product_id]), DIVIDE(SUM(Payments[payment_cents]), 100))

Payment Records =
IF(NOT ISCROSSFILTERED(Products[product_id]), COUNTROWS(Payments))

Payment Order Reach =
IF(NOT ISCROSSFILTERED(Products[product_id]), DISTINCTCOUNT(Payments[order_id]))

Payment Value Share =
DIVIDE([Reported Payment Value],
    CALCULATE([Reported Payment Value], REMOVEFILTERS(Payments[payment_type])))

Category Revenue Share =
DIVIDE([Revenue], CALCULATE([Revenue], ALLSELECTED(Products[category])))

Historical Spend per Active Buyer =
VAR VisibleOrderIDs = VALUES(Items[order_id])
VAR BuyerIDs = CALCULATETABLE(VALUES(Orders[customer_unique_id]),
    KEEPFILTERS(TREATAS(VisibleOrderIDs, Orders[order_id])))
RETURN CALCULATE(DIVIDE(AVERAGE(Customers[monetary_cents]), 100),
    KEEPFILTERS(TREATAS(BuyerIDs, Customers[customer_unique_id])))

Full-Month Revenue Growth =
VAR MonthLabel = SELECTEDVALUE('Date'[month])
VAR MonthStart = MIN('Date'[purchase_date])
VAR MonthEnd = EOMONTH(MonthStart, 0)
VAR PreviousStart = EDATE(MonthStart, -1)
VAR IsFullMonth =
    DAY(MonthStart) = 1 &&
    COUNTROWS(VALUES('Date'[purchase_date])) = DAY(MonthEnd) &&
    SELECTEDVALUE('Date'[complete_month], FALSE())
VAR PreviousIsComplete =
    CALCULATE(SELECTEDVALUE('Date'[complete_month], FALSE()), REMOVEFILTERS('Date'),
        'Date'[purchase_date] = PreviousStart)
VAR PreviousRevenue =
    CALCULATE([Revenue], FILTER(ALL('Date'), 'Date'[purchase_date] >= PreviousStart &&
        'Date'[purchase_date] < MonthStart))
RETURN IF(NOT ISBLANK(MonthLabel) && IsFullMonth && PreviousIsComplete && PreviousRevenue > 0,
    DIVIDE(COALESCE([Revenue], 0) - PreviousRevenue, PreviousRevenue))
```

**Filter semantics.** Product selection limits merchandise to the selected lines and counts distinct orders containing those lines. AOV uses selected merchandise per matching order. Repeat Purchase Rate uses qualifying orders within the visible context. Newly Observed Buyers and Returning Buyers are defined per purchase month using the buyer's first observed eligible purchase across the full extract. On a category-filtered chart, each measure counts the corresponding buyers who are active in that category. Monthly activity counts cannot be summed to get a distinct buyer total. On the customer page, segment and frequency bars use snapshot attributes with the Active Customers measure. Historical Spend per Active Buyer uses full-history spend for that currently visible group. Payments are whole-order tender records. Disable category/product slicer and visual interactions on payment visuals; the guard also blanks the measures under a product filter. Distinct customer and order totals can be smaller than sums of displayed groups.
