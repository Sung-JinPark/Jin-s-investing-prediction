"""SMA200 (daily) and Bollinger (20, 2) overlays: independent arithmetic, warm-up, no look-ahead, toggles."""
import json
import math
import statistics

import pytest

from test_trendlines_ui import run


def _bars(n=450, start_index=0):
    """Deterministic daily bars with weekday sessions; closes wander so every window differs."""
    import datetime as dt
    day, rows = dt.date(2024, 1, 1), []
    for i in range(n):
        while day.weekday() >= 5:
            day += dt.timedelta(days=1)
        close = 100 + 10 * math.sin(i / 7) + i * 0.05 + (i % 5) * 0.3
        rows.append({'session': day.isoformat(), 'session_index': start_index + i, 'open': close - 0.5,
                     'high': close + 1, 'low': close - 1, 'close': round(close, 4), 'volume': 1000 + i})
        day += dt.timedelta(days=1)
    return rows


def _sma(values, length):
    return [None if i < length - 1 else sum(values[i - length + 1:i + 1]) / length for i in range(len(values))]


def _bb(values):
    out = []
    for i in range(len(values)):
        if i < 19:
            out.append(None)
            continue
        window = values[i - 19:i + 1]
        mid = sum(window) / 20
        sd = statistics.pstdev(window)  # population, ddof=0
        out.append((mid + 2 * sd, mid, mid - 2 * sd))
    return out


def _probe(tmp_path, bars, program):
    return run(tmp_path, 'const bars=' + json.dumps(bars) + ';\n' + program)


def test_daily_sma200_and_bollinger_match_independent_arithmetic(tmp_path):
    bars = _bars()
    out = _probe(tmp_path, bars, r'''
const s=trendCoreSeries(bars,bars);process.stdout.write(JSON.stringify(s));''')
    closes = [b['close'] for b in bars]
    sma = _sma(closes, 200)
    bb = _bb(closes)
    for i in range(len(bars)):
        if sma[i] is None:
            assert out['sma200'][i] is None
        else:
            assert out['sma200'][i] == pytest.approx(sma[i], abs=1e-9)
        if bb[i] is None:
            assert out['upper'][i] is None and out['middle'][i] is None and out['lower'][i] is None
        else:
            assert (out['upper'][i], out['middle'][i], out['lower'][i]) == pytest.approx(bb[i], abs=1e-9)
    # First value exactly when 200 / 20 valid bars exist.
    assert out['sma200'][198] is None and out['sma200'][199] is not None
    assert out['middle'][18] is None and out['middle'][19] is not None


def test_unsorted_duplicate_and_invalid_rows_use_only_valid_daily_closes(tmp_path):
    bars = _bars(260)
    dirty = list(reversed(bars)) + [dict(bars[100], close=9999)]  # duplicate session (last copy wins), unsorted
    dirty.append({'session': '2099-01-01', 'session_index': 9999, 'open': 1, 'high': 1, 'low': 1, 'close': float('nan')})
    out = run(tmp_path, 'const bars=' + json.dumps(bars) + ',dirty=JSON.parse(' + json.dumps(json.dumps(dirty).replace('NaN', 'null')) + ');\n' + r'''
dirty.at(-1).close=NaN;const daily=trendCoreDaily(dirty);const s=trendCoreSeries(bars,dirty);
process.stdout.write(JSON.stringify({n:daily.length,sorted:daily.every((r,i)=>!i||daily[i-1].session_index<r.session_index),dup:daily.find(r=>r.session_index===100).close,last:s.sma200.at(-1)}));''')
    closes = [b['close'] for b in bars]
    closes[100] = 9999
    assert out['n'] == 260 and out['sorted'] and out['dup'] == 9999
    assert out['last'] == pytest.approx(sum(closes[-200:]) / 200, abs=1e-9)


def test_weekly_rows_take_daily_sma200_at_their_last_session_without_look_ahead(tmp_path):
    bars = _bars(450)
    out = _probe(tmp_path, bars, r'''
const weekly=trendWsAggregate(bars,'W'),s=trendCoreSeries(weekly,bars),daily=trendCoreSeries(bars,bars).sma200;
const cut=bars.slice(0,300),weeklyCut=trendWsAggregate(cut,'W'),sCut=trendCoreSeries(weeklyCut,cut);
const tail=weeklyCut.length-1;
process.stdout.write(JSON.stringify({ok:weekly.every((row,i)=>s.sma200[i]===daily[bars.findIndex(b=>b.session_index===row.last)]),
 prefix:weeklyCut.slice(0,tail).every((row,i)=>sCut.sma200[i]===s.sma200[i]&&sCut.middle[i]===s.middle[i]),
 weeklyBbFirst:s.middle.findIndex(v=>v!==null),weeklySmaFirst:weekly[s.sma200.findIndex(v=>v!==null)].last}));''')
    assert out['ok']
    assert out['prefix']  # later daily bars never change earlier weekly values
    assert out['weeklyBbFirst'] == 19  # BB uses 20 weekly bars, not 20 days
    assert out['weeklySmaFirst'] >= 199  # 200 *days*, never 200 weeks


def test_intraday_rows_use_previous_closed_session(tmp_path):
    bars = _bars(230)
    out = _probe(tmp_path, bars, r'''
const day=bars.at(-1),rows=[{session:day.session,session_date:day.session,time:'10:00',session_index:day.session_index-.2,close:day.close},{session:day.session,session_date:day.session,time:'15:00',session_index:day.session_index+.2,close:day.close}];
const s=trendCoreSeries(rows,bars),daily=trendCoreSeries(bars,bars).sma200;
process.stdout.write(JSON.stringify({intraday:s.sma200,previous:daily.at(-2),today:daily.at(-1)}));''')
    assert out['intraday'] == [out['previous'], out['previous']]
    assert out['previous'] != out['today']


def test_short_view_draws_from_first_visible_bar_and_toggles_hide_all_parts(tmp_path):
    bars = _bars(450)
    out = _probe(tmp_path, bars, r'''
const visible=bars.slice(-63),values=trendCoreSeries(bars,bars),m={first:visible[0].session_index,end:visible.at(-1).session_index,x:i=>i,y:p=>p};
const on=trendCoreOverlayMarkup(m,bars,values,['ma200','bb']),smaOnly=trendCoreOverlayMarkup(m,bars,values,['ma200']),off=trendCoreOverlayMarkup(m,bars,values,[]);
const firstX=Number((on.match(/data-trend-core-line="sma200" d="M([\d.]+)/)||[])[1]);
const again=trendCoreOverlayMarkup(m,bars,values,['ma200','bb']);
process.stdout.write(JSON.stringify({firstX,firstVisible:visible[0].session_index,groups:(on.match(/data-trend-core=/g)||[]).length,fills:(on.match(/data-trend-core-fill/g)||[]).length,smaOnly:smaOnly.includes('data-trend-core="bb"'),off,same:on===again}));''')
    # One bar before the window is included so the line enters from the left edge.
    assert out['firstX'] == out['firstVisible'] - 1
    assert out['groups'] == 2 and out['fills'] == 1
    assert out['smaOnly'] is False and out['off'] == '' and out['same']


def test_warmup_gap_is_left_empty_not_filled(tmp_path):
    bars = _bars(150)
    out = _probe(tmp_path, bars, r'''
const values=trendCoreSeries(bars,bars),m={first:0,end:149,x:i=>i,y:p=>p};
const markup=trendCoreOverlayMarkup(m,bars,values,['ma200','bb']);
process.stdout.write(JSON.stringify({sma:(markup.match(/data-trend-core-line="sma200" d="([^"]*)"/)||[])[1],bbStart:Number((markup.match(/data-trend-core-line="upper" d="M([\d.]+)/)||[])[1]),
 text:trendCoreText({keys:['ma200','bb'],values,position:new Map(bars.map((b,i)=>[b.session_index,i]))},5,v=>v.toFixed(2))}));''')
    assert out['sma'] == ''  # fewer than 200 sessions: no SMA200 path at all
    assert out['bbStart'] == 19
    assert out['text'] == '200일선 데이터 부족 · BB 상단 데이터 부족 · 중심 데이터 부족 · 하단 데이터 부족'


def test_prefs_default_on_migrate_once_and_respect_user_off(tmp_path):
    out = run(tmp_path, r'''
const memory=new Map();globalThis.localStorage={getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,v)};
const fresh=trendWsPrefs().indicators;
memory.set(TREND_WS_PREFS_KEY,JSON.stringify({indicators:['rsi']}));const migrated=trendWsPrefs().indicators;
trendWsPrefsSave(trendWsPrefs());trendCoreToggle('bb');const afterOff=trendWsPrefs().indicators;
trendCoreToggle('bb');const afterOn=trendWsPrefs().indicators;
globalThis.localStorage={getItem(){throw new Error('blocked');},setItem(){throw new Error('blocked');}};trendCoreToggle('ma200');const blocked=trendWsPrefs().indicators;
process.stdout.write(JSON.stringify({fresh,migrated,afterOff,afterOn,blocked,labels:TREND_WS_INDICATORS.filter(r=>TREND_CORE_KEYS.includes(r[0])).map(r=>r[1])}));''')
    assert out['fresh'] == ['ma200', 'bb']
    assert set(out['migrated']) == {'ma200', 'bb', 'rsi'}
    assert 'bb' not in out['afterOff'] and 'ma200' in out['afterOff']
    assert 'bb' in out['afterOn']
    assert 'ma200' not in out['blocked']  # storage blocked: the toggle still holds for this page
    assert out['labels'] == ['200일 이동평균선', '볼린저밴드 (20, 2)']
