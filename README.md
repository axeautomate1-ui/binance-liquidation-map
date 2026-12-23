# binance-liquidation-map

**Where would the next Binance futures liquidations be?** An estimated liquidation map in your terminal: longs below the price, shorts above. One Python file, standard library only, no API key.

Live charts, updated every 10 minutes: **[perpguard.com/binance-liquidation-map](https://perpguard.com/binance-liquidation-map)** ([BTC](https://perpguard.com/binance-liquidation-map/BTCUSDT) · [ETH](https://perpguard.com/binance-liquidation-map/ETHUSDT) · [SOL](https://perpguard.com/binance-liquidation-map/SOLUSDT) and the 100 most traded contracts).

```
$ python liqmap.py BTCUSDT
BTCUSDT  price 47153.3  (estimate, USD per 1% band)
 +12%       52811.7  short  #########                                $19.75M
 +11%       52340.2  short  #############                            $29.41M
 +10%       51868.6  short  ##############                           $30.36M
  +9%       51397.1  short  #############                            $29.19M
  +8%       50925.6  short  ######################################## $87.48M
  +7%         50454  short  ##########                               $20.87M
  +6%       49982.5  short  ##############################           $66.20M
  +5%         49511  short                                           $0.0K
  +4%       49039.4  short  #                                        $2.49M
  +3%       48567.9  short  ###                                      $6.99M
  +2%       48096.4  short  ##                                       $3.53M
  +1%       47624.8  short                                           $0.0K
              --- price ---
  -1%       46681.8  long   ###                                      $6.23M
  -2%       46210.2  long   #####                                    $11.33M
  -3%       45738.7  long   ##########                               $21.50M
  -4%       45267.2  long   ######                                   $12.08M
  -5%       44795.6  long   ##                                       $4.12M
  -6%       44324.1  long   #######################                  $50.91M
  -7%       43852.6  long   #######################                  $50.03M
  -8%         43381  long   ################################         $70.16M
  -9%       42909.5  long   #####################################    $82.00M
 -10%         42438  long   ###################################      $76.31M
 -11%       41966.4  long   ###################################      $75.71M
 -12%       41494.9  long   ###################################      $76.77M
```

## Usage

```
python liqmap.py SOLUSDT               # +/-12% around the price, 7 days of history
python liqmap.py ETHUSDT --range 20    # wider
python liqmap.py BTCUSDT --hours 499   # longer history
python liqmap.py BTCUSDT --json        # machine-readable
```

## How it works, and what it cannot know

No exchange publishes the liquidation price of open positions, so **every liquidation map or heatmap is an estimate, this one included**.

1. Hourly open interest: each hour of growth is new positions opened around that hour's price, one long and one short per contract.
2. They are spread over assumed leverages (5x 15%, 10x 30%, 20x 30%, 50x 15%, 100x 10%; edit `LEVERAGES`), which gives their liquidation prices.
3. Levels the price has touched since are removed. When open interest falls further, what is left shrinks with it.

Not visible: positions opened before the window, added margin, cross margin, the real leverage mix. Compare the bars with each other rather than reading the amounts as exact. The map shows where a move would force orders, not where the price is going.

## Put the live map on your site

Free, no account:

```html
<iframe src="https://perpguard.com/embed/liquidation-map/BTCUSDT" title="BTC liquidation map" width="100%" height="460" style="border:0" loading="lazy"></iframe>
<p><a href="https://perpguard.com/binance-liquidation-map/BTCUSDT">BTC liquidation map</a> by PerpGuard</p>
```

## Related

- [Liquidations that already happened, by price and hour](https://perpguard.com/binance-liquidation-heatmap/BTCUSDT)
- [binance-liquidation-price](https://github.com/axeautomate1-ui/binance-liquidation-price): your own exact liquidation price
- [binance-liquidation-alert](https://github.com/axeautomate1-ui/binance-liquidation-alert): a message before the price gets there
- [binance-futures-liquidations-daily](https://github.com/axeautomate1-ui/binance-futures-liquidations-daily): daily liquidation data, CSV and JSON

MIT. Made by [PerpGuard](https://perpguard.com). Not affiliated with Binance.
