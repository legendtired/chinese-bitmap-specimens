# 三菱 GOT1000 Unicode Standard 原生点阵

| 固定样图 | 原始成员 | 字框（全宽 / 半宽） |
|---|---|---|
| ![12点黑体](../assets/specimens/mitsubishi_got1000_unicode_gothic_12.png) | G1F12SLG.FON | 12×12 / 6×12 |
| ![16点黑体](../assets/specimens/mitsubishi_got1000_unicode_gothic_16.png) | G1F16SLG.FON | 16×16 / 8×16 |
| ![16点明朝体](../assets/specimens/mitsubishi_got1000_unicode_mincho_16.png) | G1F16SLM.FON | 16×16 / 8×16 |

## 溯源

[三菱电机原厂 GOT1000 系统软件归档](https://www.mitsubishielectric.co.jp/fa/download/software/detailsearch.page?kisyu=/got&mode=software&shiryoid=0000000255)：2006-10-23 发布的 Ver2 系统包，GT11QVGA/FONT 下三款成员，与2009年保存的 Ver3 包 Os1000/FONT/gt11 三款同名成员解压后 RAW 字节一致。2000-01-01 的 ZIP 成员时间疑为默认时间，不能推定字体创作时间。 [原厂手册](https://dl.mitsubishielectric.com/dl/fa/document/manual/got/sh080530eng/sh080530engr.pdf#page=67) 与 [产品目录](https://dl.mitsubishielectric.com/dl/fa/document/catalog/got/l08087eng/l08087engd.pdf#page=77) 明确区分 Unicode 2.1 Standard（12、16点）位图、HQ、TrueType、Stroke、Windows 字体等；GT11 标准为日本地区字形。本条目确认的是原机固有点阵及最迟2006年已使用的证据，不能据此断言字体本身独立日本设计、专为中国设计，或创作于2006年。16点明朝体原机存储为一位点阵，但原始设计是否经过轮廓转换未证实；本次读取不做轮廓取模。

## 覆盖与核验

三个解压成员均为 1,442,464 字节。每份 Unicode 索引含 65,536 项，偏移32，以小端32位值定位 `0x42020 + offset`。每字16行 MSB 左，12点取前12行与高12位/6位，16点全16行与高16/8位；固定三行样图原字号、2像素行间，无补画。按有效索引确认 36,758 个 Unicode 码位（36,721 非空、37 原生空白），20,902 个基本区汉字全部非空（包括GB2312全部6,763个），含原生95个可打印半角 ASCII。排除28,777共享占位，保留独立原空白，不把空位假称字符覆盖。

G1F12SLG 与 G1F12STG、G1F16SLG 与 G1F16STG、G1F16SLM 与 G1F16STM 以 20,902 汉字逐字同形确认分别合为三项，不推断所有非汉字符号也相同。旧 D025 仅比较其他 GBM/BGG 银行，并已排除它们，不改此前结论。此批非对旧候选重新命名。Oct27 已有 BDF 库按共同汉字裁外白比较，12黑体最高 64/6356，16黑体最高 34/8157，16明朝体最高 13/6356；另核27份后期或研究 BDF 未见更高重合。非现行270项完整查重，不因此判定字体独立创作。

## 重绘固定样图

凭已自备原厂/归档系统包在本地运行：

```sh
python scripts/render_mitsubishi_got_specimens.py --archive /path/to/local/archive --output-directory local-research/generated
```

程序只接收三个解压字模哈希匹配的成员，按固定样文绘制，不含字模、完整字库、ROM 或原固件。固定样图与独立 BDF 回读的对应字模逐像素相同；不发布 BDF 及索引映射清单。公开技术资料与原厂系统包的可获取性不等于完整字体可再分发，相关权利仍归权利方。

解压 RAW SHA256：

- G1F12SLG：`d386e6d09b20a6678e955443d94689ad2e7ac6390664eb26275f6ffca00fda84`
- G1F16SLG：`3857bb8523506e4e1e6dbcd97def0c60fbc7fcb155265bed76a27a6ac969cb1f`
- G1F16SLM：`19619d1a65b5d447c821899834285b2a9deb3eb8f49fb8d2180fe10630953e71`
