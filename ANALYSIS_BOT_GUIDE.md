# 🤖 AI Trading Analysis Bot - User Guide

## What It Does

The Analysis Bot uses Claude AI to analyze your trading screenshots and provide:
- ✅ Technical analysis (support/resistance, patterns, trends)
- ✅ Momentum & indicator analysis
- ✅ Market sentiment insights
- ✅ Detailed LONG and SHORT trade setups
- ✅ Risk assessment & position sizing
- ✅ Price predictions with probability

---

## Setup (One-Time)

### Step 1: Get Claude API Key

1. Go to **https://console.anthropic.com**
2. Sign up or log in
3. Click **"API Keys"** in the left sidebar
4. Click **"Create Key"**
5. Copy your API key (starts with `sk-ant-api03-...`)

### Step 2: Install Dependencies

```bash
pip install anthropic --break-system-packages
```

Or install everything:
```bash
pip install -r requirements_modern.txt --break-system-packages
```

---

## How to Use

### Step 1: Start the Dashboard
```bash
streamlit run btc_detector_modern.py
```

### Step 2: Scroll to Bottom
Look for the **"🤖 AI Trading Analysis Bot"** section

### Step 3: Enter API Key
- Paste your Claude API key in the password field
- You'll see "✓ Key Set" when valid

### Step 4: Upload Screenshots
- Click "Browse files" or drag & drop
- Upload multiple screenshots:
  - TradingView charts
  - CoinAnk liquidation maps
  - Sentiment indicators
  - Volume profiles
  - Any trading tool screenshots

### Step 5: Click "🚀 Analyze with Claude AI"
- Wait 10-20 seconds
- Claude will analyze ALL screenshots together
- Get comprehensive analysis

---

## What Screenshots Work Best?

### ✅ Excellent:
- **TradingView charts** with indicators (RSI, MACD, Volume)
- **CoinAnk liquidation heatmaps** (like your examples)
- **Multiple timeframes** of same chart (1h, 4h, 1D)
- **Order book depth** screenshots
- **Funding rate** charts
- **Sentiment gauges** (Fear & Greed)

### ⚠️ Okay:
- Price-only charts (less context)
- News headlines (text-based)
- Social media screenshots

### ❌ Won't Work:
- Blurry/low-quality images
- Non-trading related screenshots
- Pure text documents

---

## Understanding the Analysis

### 📊 Technical Analysis Section
```markdown
## 📊 Technical Analysis
- Key support: $67,500, $66,800 (strong buying zones)
- Key resistance: $69,200, $70,000 (profit-taking levels)
- Trend: Bullish on 4H, neutral on 1H
- Pattern: Ascending triangle forming
```

**What this means:**
- If price hits support = good entry for long
- If price breaks resistance = continuation higher
- Pattern tells you what's likely to happen next

---

### 📈 Momentum & Indicators
```markdown
## 📈 Momentum & Indicators
- RSI: 58 (neutral, room to move up)
- MACD: Bullish crossover on 1H
- Volume: Increasing on green candles
- 50 EMA: Price above, acting as support
```

**What this means:**
- RSI < 30 = oversold (buy opportunity)
- RSI > 70 = overbought (sell opportunity)
- MACD crossover = trend change signal
- Volume confirms if move is real

---

### 💭 Market Sentiment
```markdown
## 💭 Market Sentiment
- Liquidation heatmap: Heavy shorts at $70K
- Long/Short ratio: 60/40 (slightly bullish)
- Funding rate: +0.01% (neutral)
- Fear & Greed: 65 (Greed territory)
```

**What this means:**
- Heavy shorts at level = likely to push through (short squeeze)
- Funding rate positive = longs paying shorts (caution)
- Greed = market might be topping

---

### 🎯 Trade Setups

#### LONG Setup Example:
```markdown
### LONG Setup:
- Entry: $68,200 - $68,500
- Stop Loss: $67,800 (-$400, 0.58%)
- TP1: $69,000 (+$600, 0.88%) - Risk/Reward 1.5:1
- TP2: $69,800 (+$1,400, 2.05%) - Risk/Reward 3.5:1
- TP3: $70,500 (+$2,100, 3.07%) - Risk/Reward 5.25:1

Confirmation needed:
- Break above $68,500 with volume
- RSI staying above 50
- 1H candle close above entry
```

**How to use this:**
1. **Wait for entry zone** - Don't chase
2. **Set stop loss** immediately after entry
3. **Take partial profits** at each TP level
   - TP1: Take 30% off (secure some profit)
   - TP2: Take 40% off (move stop to breakeven)
   - TP3: Take remaining 30% off
4. **Watch confirmations** - Don't enter blindly

---

#### SHORT Setup Example:
```markdown
### SHORT Setup:
- Entry: $69,800 - $70,000
- Stop Loss: $70,400 (+$500, 0.71%)
- TP1: $69,200 (-$700, 1.00%) - Risk/Reward 1.4:1
- TP2: $68,500 (-$1,400, 2.00%) - Risk/Reward 2.8:1
- TP3: $67,800 (-$2,100, 3.00%) - Risk/Reward 4.2:1

Confirmation needed:
- Rejection at resistance with wick
- Volume spike on red candle
- RSI divergence (lower highs)
```

---

### ⚠️ Risk Assessment
```markdown
## ⚠️ Risk Assessment
- Current risk: MEDIUM
- Invalidation: Close above $70,500 (invalidates short)
- Position size: 2-3% of capital max
- Leverage: 3x max (5x for experienced)

Events to watch:
- Fed announcement at 2 PM EST
- CME futures close in 3 hours
- Major whale wallet movement
```

**What this means:**
- Risk level = how confident you should be
- Invalidation = exit immediately if this happens
- Position size = how much to risk
- Events = could cause sudden moves

---

### 🔮 Price Prediction
```markdown
## 🔮 Price Prediction

Short-term (4-24h): 70% chance of move to $69,500
- Bullish scenario: Break $69K, rally to $70K
- Bearish scenario: Reject $69K, drop to $67.5K

Medium-term (1-7d): 60% chance of $72K test
- Bullish path: Consolidate, then breakout
- Bearish path: Double top, correction to $65K
```

**How to interpret:**
- Percentage = Claude's confidence level
- Higher % = more likely scenario
- Lower % = possible but less probable
- Always have plan for both scenarios

---

## Pro Tips for Best Results

### 1. Upload Multiple Screenshots
```
Good: Just 1 TradingView chart
Better: 3 charts (1H, 4H, 1D timeframes)
Best: 5+ images (charts + liquidation + sentiment)
```

### 2. Include Context
- Upload charts with indicators visible
- Include volume bars
- Show multiple timeframes
- Add liquidation maps if available

### 3. Ask Specific Questions
After getting analysis, you can modify the prompt to ask:
- "Focus on 4-hour timeframe only"
- "Give me a scalping setup for next hour"
- "What if price breaks $70K?"

### 4. Combine with Bot Data
The analysis includes current BTC price from the bot, so it's always up-to-date!

---

## Example Workflow

**Morning Routine:**
1. Check manipulation detector (wash trading, pump/dump)
2. Upload your saved TradingView screenshots
3. Get Claude analysis
4. Set alerts at key levels mentioned
5. Wait for trade setup confirmations

**Active Trading:**
1. Screenshot shows potential setup
2. Upload to bot
3. Get detailed entry/exit/stop levels
4. Execute trade with proper risk management
5. Update stop loss as price moves

**Evening Review:**
1. Upload screenshots of your trades
2. Ask Claude to review your entries/exits
3. Learn from the analysis
4. Plan tomorrow's setups

---

## Cost & Limits

### API Pricing (as of Feb 2026):
- **Claude Sonnet 4**: ~$3 per million tokens
- **Per analysis**: ~$0.05-0.15 (depending on image count)
- **50 analyses**: ~$2.50-7.50/month

Very affordable for serious traders! 💰

### Rate Limits:
- **Free tier**: 50 requests/day
- **Paid tier**: 1000 requests/day
- Analysis takes 10-20 seconds

---

## Security & Privacy

### Your API Key:
- ✅ Stored only in browser session
- ✅ Never saved to file
- ✅ Encrypted in transit
- ✅ Only you can see it

### Your Screenshots:
- ✅ Sent directly to Anthropic (not stored by us)
- ✅ Anthropic doesn't train on your data (API policy)
- ✅ No one else sees your charts
- ✅ Analysis is private to you

---

## Troubleshooting

### "Invalid API Key"
- Check you copied the full key
- Make sure it starts with `sk-ant-api03-`
- Verify key is active in console.anthropic.com

### "Analysis Failed"
- Check internet connection
- Verify API key has credits
- Make sure images are valid (PNG/JPG)
- Try with fewer images first

### "Rate Limit Exceeded"
- Wait a few minutes
- Upgrade API tier if needed
- Reduce analysis frequency

### "Slow Analysis"
- Multiple images take longer
- Large images (>5MB) are slower
- Claude processes sequentially
- Wait up to 30 seconds for complex analysis

---

## Advanced Usage

### Custom Analysis Prompts
You can modify the analysis prompt in the code to:
- Focus on specific indicators
- Get swing trade setups only
- Request options strategy
- Ask for risk/reward optimization

### Batch Analysis
Upload 10-20 screenshots from different assets:
- BTC, ETH, SOL charts
- Compare multiple markets
- Find best opportunities
- Correlation analysis

### Historical Review
Upload old screenshots with notes:
- Review past trades
- Learn from mistakes
- Backtest strategies
- Improve decision-making

---

## What Makes This Powerful?

### 1. Multi-Modal Analysis
Claude sees EVERYTHING in your screenshots:
- Price action
- Indicators
- Volume
- Liquidations
- Text annotations
- Drawing tools

### 2. Context-Aware
Knows current BTC price from live feed, so analysis is always relevant

### 3. Comprehensive
Gets ALL sections in one shot:
- Technical
- Sentiment  
- Trade setups
- Risk assessment
- Predictions

### 4. Actionable
Not just "price might go up" - gives you:
- Exact entry prices
- Exact stop loss
- Exact take profits
- Risk/Reward ratios
- Confirmation signals

---

## Example Analysis Output

```markdown
# 📊 AI Analysis Results

## 📊 Technical Analysis
Current price is consolidating in a tight range between $68,200-$68,800. 
The liquidation heatmap shows massive short positions stacked at $70,000, 
creating a strong magnet effect.

**Key Levels:**
- Major Support: $67,500 (previous swing low)
- Minor Support: $68,100 (current consolidation floor)
- Minor Resistance: $68,900 (intraday high)
- Major Resistance: $70,000 (psychological + liquidation cluster)

**Pattern:** Ascending triangle forming on 4H chart with higher lows 
and flat resistance at $68,900. Typically bullish continuation pattern.

## 📈 Momentum & Indicators
- **RSI (4H):** 56 - Neutral zone, room for upside
- **MACD:** Bullish crossover just occurred 2 hours ago
- **Volume:** Increasing on green candles, decreasing on red (bullish)
- **50 EMA:** Price trading above at $67,800 - acting as dynamic support

## 💭 Market Sentiment
The liquidation heatmap reveals:
- 400M in short liquidations at $69,500-$70,000
- Only 150M in long liquidations at $67,000-$67,500
- Long/Short ratio: 58/42 (slightly bullish)
- Funding rate: +0.008% (neutral, longs paying very little)

**Sentiment:** Cautiously bullish. Market is coiled for a move, 
with shorts positioned poorly for a squeeze.

## 🎯 Trade Setups

### LONG Setup (PREFERRED):
**Entry:** $68,300 - $68,500 (current consolidation)
**Stop Loss:** $67,900 (-$500 max, 0.73%)
**Take Profits:**
- TP1: $69,000 (+$600, 0.88%) - R:R 1.2:1
- TP2: $69,800 (+$1,400, 2.05%) - R:R 2.8:1  
- TP3: $70,500 (+$2,100, 3.08%) - R:R 4.2:1

**Confirmations needed:**
- Break above $68,900 with 1H candle close
- Volume increase on breakout (>1000 BTC)
- RSI holding above 55

**Why this works:** Ascending triangle breakout targeting the 
liquidation cluster. Short squeeze fuel available.

### SHORT Setup (ALTERNATIVE):
**Entry:** $69,900 - $70,200 (if price reaches)
**Stop Loss:** $70,600 (+$500, 0.71%)
**Take Profits:**
- TP1: $69,200 (-$800, 1.14%) - R:R 1.6:1
- TP2: $68,500 (-$1,500, 2.14%) - R:R 3:1
- TP3: $67,800 (-$2,200, 3.14%) - R:R 4.4:1

**Confirmations needed:**
- Rejection wick at $70K
- RSI divergence (price higher, RSI lower)
- Volume spike on rejection candle

**Why this works:** Psychological resistance + massive profit-taking 
zone. If rejected, steep drop likely.

## ⚠️ Risk Assessment
**Current Risk Level:** MEDIUM

**Invalidation Levels:**
- Long invalidated if close below $67,500
- Short invalidated if close above $70,800

**Position Sizing:**
- Conservative: 1-2% of capital
- Moderate: 2-3% of capital  
- Aggressive: 3-5% of capital

**Leverage Recommendation:** 3-5x max
(Higher leverage = tighter stop needed)

**Events to Watch:**
- Bitcoin ETF flows announcement at 4 PM EST
- Whale wallet (3K BTC) active last hour
- Binance funding rate reset in 2 hours

## 🔮 Price Prediction

**Short-term (Next 4-24 hours):**
75% probability: Move to $69,500-$70,000 range
- Path: Break $68,900 → consolidate → push to $70K
- Timeline: 6-12 hours for initial break, 18-24 hours for $70K test

**Medium-term (Next 1-7 days):**
60% probability: Test $72,000-$73,000
- Bullish scenario: Clean break above $70K triggers FOMO rally
- Bearish scenario: Double top at $70K, correction to $65K

**Alternative Scenarios:**
- 20% chance: Chop between $67K-$69K for 2-3 days
- 5% chance: Flash crash to $65K on negative news

**Confidence:** Moderate-High on short-term, Moderate on medium-term

---

**Analysis completed at:** 5:30 PM EST, Feb 15, 2026
**Current BTC Price:** $68,785
**Analysis based on:** 4 screenshots (TradingView 4H, CoinAnk liquidation map, 
Volume profile, Funding rate chart)
```

---

## 🎯 Next Steps

1. **Get your API key** from console.anthropic.com
2. **Install anthropic package**
3. **Upload your screenshots**
4. **Start trading smarter!**

The Analysis Bot is like having a professional trader analyze your charts 24/7! 🚀

---

**Questions?** The bot works best when you:
- Upload clear, high-quality screenshots
- Include multiple timeframes
- Add context (liquidations, sentiment, volume)
- Review the full analysis before trading

Happy trading! 📈💰
