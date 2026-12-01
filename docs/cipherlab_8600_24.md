# 欣技 CipherLab 8600 · 24×24

- [2014年 FORGE Batch 软件保存页](https://www.vvvsystem.cz/cipherlab/download.htm)；[厂商新版软件](https://www.cipherlab.com/en/download-c2097/Utility-Driver.html)。2014-01-09 V1.00，2015-07-15 V1.10 对应GB2312区逐字节相同。
- [{"name": "Font8600-SimplifiedChinese24.shx", "bytes": 1473360, "sha256": "da43b2e56b52b4ff579eacd10ca7658ee36ee424c3e4761b7a3a3277e7596f62"}, {"name": "S3 decoded image", "bytes": 589336, "sha256": "0de0ec103c579fc232b7e2cf62f4d45c059783da08a4a461ef13dd7d36218797"}]
- 原始S3记录校验通过；地址0x14800044开始，每字72B，24×24逐行LSB，GB2312从A1A1起按94列；整槽保留，原生全角英数随中文保留。
- 全部6,763个非空GB2312汉字，7,445个GB2312 Unicode（含原空格、全角英数），733个未编码源槽。
- 267/268份现有BDF按共同汉字裁外空白比较，最高1/4383=0.0228%；HP-UX Sung42未取得。 12/16/20点已排除重复或高度近似。
- 未确认开放再分发授权，仅公开固定样图及来源。
