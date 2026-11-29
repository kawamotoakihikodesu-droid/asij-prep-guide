#!/usr/bin/env python3
"""
Generate Japanese narration audio clips using macOS `say` (Kyoko voice)
and synthesize a warm, gentle pastel lo-fi music-box/marimba background track.
Outputs timing metadata to build/slides_timing.json.
"""
import json
import math
import os
import struct
import subprocess
import wave

BASE_DIR = "/Users/akismac/.gemini/antigravity/scratch/asij-prep-guide"
BUILD_DIR = os.path.join(BASE_DIR, "build")
AUDIO_DIR = os.path.join(BUILD_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

SLIDES = [
    {
        "id": 1,
        "chapter": "01 / 12  はじめに",
        "title": "A-JIS → ASIJ 転入パーフェクトガイド！",
        "subtitle": "13歳からスタート！Grade 9 合格＆夢のParsonsへのロードマップ",
        "character": "mirai_welcome.png",
        "theme": "lavender",
        "layout": "hero",
        "bullets": [
            "ターゲット：現在 Grade 8（13歳）→ 翌年8月 ASIJ Grade 9（高1）入学",
            "大きな夢：NYC Parsonsで「デザイン × ビジネス」を学ぶ！",
            "このビデオでわかること：受験の仕組み・必要書類・テスト・エッセイ・面接・出願カレンダー"
        ],
        "badge": "約7〜8分で完全マスター",
        "segments": [
            ("こんにちは！ガイドのミライだよ！", "こんにちは！ガイドのミライだよ！"),
            ("今日はアオバ・ジャパン、エイ・ジェイ・アイ・エスから、アメリカンスクール・イン・ジャパン、エー・エス・アイ・ジェイの高校・グレードナインへの転入に向けた、パーフェクト対策ガイドをいっしょに見ていこう！", "今日はA-JISからASIJの高校・Grade 9への転入に向けた、パーフェクト対策ガイドをいっしょに見ていこう！"),
            ("デザインとビジネスをニューヨークのパーソンズで学ぶ、というすてきな夢に向かって、今やるべきことと出願カレンダーをわかりやすく解説するよ！", "デザインとビジネスをNYC Parsonsで学ぶ夢に向かって、今やるべきことと出願カレンダーをわかりやすく解説するよ！")
        ]
    },
    {
        "id": 2,
        "chapter": "02 / 12  出願資格",
        "title": "まず知っておこう！4つの基本ルール",
        "subtitle": "ASIJには国籍要件はないけれど、大切な4つの条件があるよ",
        "character": "mirai_calendar.png",
        "theme": "coral",
        "layout": "cards",
        "bullets": [
            "① 東京在住者は「8月入学」のみ！|学期途中の転入（Mid-Year）はNG。毎年11月開始の定期出願で翌年8月入学を狙おう！",
            "② 東京都内（通学圏内）に保護者と同居|ASIJ在学中は、保護者といっしょに通学圏内に住んでいることが条件だよ。",
            "③ 保護者のうち最低1名の流暢な英語力|学校からの連絡や面談をスムーズに行うため、話す・読む・書く力が必要だよ。",
            "④ 英語で学ぶ必要性（A-JIS在籍は強み！）|A-JISで英語環境で学んできた実績は、とても大きなアピールポイントになるよ！"
        ],
        "badge": "最重要ルール",
        "segments": [
            ("まずいちばん最初に知っておきたいのが、ASIJの4つの出願資格だよ。", "まず最初に知っておきたいのが、ASIJの4つの出願資格だよ。"),
            ("ASIJはアメリカ国籍じゃなくても出願できるけれど、いちばん大事なのは、東京に住んでいる家庭は学期途中の転入ができない、というルール！", "東京在住の家庭は「学期途中の転入（Mid-Year Transfer）」ができないのが最重要ルール！"),
            ("だから毎年11月中旬にスタートする定期出願で、次の年の8月の新学期からグレードナインとして入学するスケジュールで準備を進めよう。", "毎年11月中旬開始の定期出願で、翌年8月のGrade 9入学を目指して準備を進めよう！"),
            ("ほかにも、保護者といっしょに通学圏内に住んでいること、保護者のうち最低1名が学校とスムーズにやり取りできる英語力を持っていること、そして英語で学ぶ必要性があることが条件だよ。", "通学圏内での保護者同居、保護者1名以上の英語力、英語教育の必要性が条件だよ。"),
            ("アオバで英語環境で学んできた実績は、とっても大きな強みになるから自信を持ってね！", "A-JISでの英語学習実績は大きな強み！自信を持ってね！")
        ]
    },
    {
        "id": 3,
        "chapter": "03 / 12  選考のしくみ",
        "title": "ASIJの審査ってどうなってる？",
        "subtitle": "一発テストじゃない！ポータルを使った「総合審査（Holistic Review）」",
        "character": "mirai_study.png",
        "theme": "mint",
        "layout": "cards",
        "bullets": [
            "① Veracross（ベラクロス）ポータルで一元管理|願書・成績表・推薦状・エッセイ・テスト結果をすべてオンラインで提出するよ。",
            "② ローリング審査（Rolling Admission）|決まった一斉締切はなく、書類がすべて揃った人から順番に審査される仕組み！",
            "③ 早めの完成が圧倒的に有利！|11月中旬にポータルが開いたらすぐ動き、遅くとも1月中旬までに書類を揃えよう。",
            "④ 成績＋人柄＋将来性のトータル評価|テストの点数だけでなく、普段の学びや夢への情熱もしっかり見てもらえるよ！"
        ],
        "badge": "書類が揃った順に審査！",
        "segments": [
            ("つぎに、ASIJの選考のしくみを見ていこう！", "つぎに、ASIJの選考のしくみを見ていこう！"),
            ("日本の高校受験みたいな一発勝負のペーパーテストではなく、成績・テスト・エッセイ・推薦状・面談をトータルで見る、ホリスティック・レビューと呼ばれる総合審査だよ。", "一発勝負のテストではなく、成績・エッセイ・推薦状・テスト・面談を総合的に見る審査だよ。"),
            ("すべての手続きは、ベラクロスという専用オンラインポータルから進めるよ。", "手続きはすべて「Veracross（ベラクロス）」オンラインポータルで進めるよ。"),
            ("そして超重要なポイント！ASIJはローリング審査といって、書類がぜんぶ揃った人から順番に審査して合格を出していく仕組みなんだ。", "超重要：ASIJは「ローリング審査」！書類が全部揃った人から順番に審査されるよ。"),
            ("枠が埋まる前に最初の審査グループに入れるように、11月中旬にポータルが開いたらすぐ動いて、1月中旬までにフルセットを完成させるのが合格のコツだよ！", "11月中旬のオープン直後に動き出し、1月中旬までに書類を揃えるのが合格のコツ！")
        ]
    },
    {
        "id": 4,
        "chapter": "04 / 12  必要書類＆追記チェック",
        "title": "出願に必要な書類＆見落とし厳禁リスト",
        "subtitle": "基本6点セット＋忘れやすい追加アイテムをまとめてチェック！",
        "character": "mirai_study.png",
        "theme": "lavender",
        "layout": "two_col",
        "bullets": [
            "【基本6点セット】|・オンライン願書（Veracross）\n・英文成績表（過去2年分＋最新1学期）\n・推薦状3通（英語・数学・カウンセラー等）\n・生徒本人の英文エッセイ\n・標準学力テスト結果（過去18ヶ月以内）\n・スクリーニング面談（必要時）",
            "【★追記！忘れやすい必須＆加点アイテム】|・出願料（Application Fee）の支払い\n・パスポート／在留カード・顔写真\n・保護者ステートメント（家族の教育方針）\n・健康診断書＆予防接種記録（入学手続き用）\n・★デザイン作品ポートフォリオ（任意・面接での最強アピール武器！）"
        ],
        "badge": "早めの準備がカギ",
        "segments": [
            ("出願に必要な書類を確認しよう！基本の6点セットに加えて、見落としやすい大切なアイテムも追記したよ。", "出願に必要な基本6点セット＋見落としやすい追加アイテムを確認しよう！"),
            ("基本の6点は、ベラクロスのオンライン願書、アオバから取り寄せる過去2年分と最新の英文成績表、先生3名にお願いする機密推薦状、生徒エッセイ、標準学力テスト、そして必要に応じた面談だよ。", "基本6点：願書、過去2年＋最新の英文成績表、推薦状3通、生徒エッセイ、標準テスト、面談。"),
            ("ここに追加で気をつけたいのが、出願料の支払い、パスポートや顔写真の準備、保護者の方が書く教育方針のアンケート、そして合格後に必要になる予防接種と健康診断の記録だよ。", "追記チェック：出願料、パスポート・写真、保護者ステートメント、予防接種・健康診断記録も確認しよう！"),
            ("さらにパーソンズを目指すキミへの特別アドバイス！必須ではないけれど、これまでに描いたスケッチやデザイン作品をまとめたミニ・ポートフォリオを作っておくと、エッセイや面談で本気度を伝える最強の武器になるよ！", "特別アドバイス：デザイン作品のミニ・ポートフォリオを作っておくと、面談での最強の武器になるよ！")
        ]
    },
    {
        "id": 5,
        "chapter": "05 / 12  標準学力テスト対策",
        "title": "MAP・ISA・SSAT テスト攻略法",
        "subtitle": "英検やTOEFLはNG！まずA-JISの学内テストを確認しよう",
        "character": "mirai_study.png",
        "theme": "sky",
        "layout": "cards",
        "bullets": [
            "★最優先チェック：A-JISの学内テスト！|直近18ヶ月以内にA-JISで MAP Test または ISA を受けていれば、公式レポート提出だけでOK！",
            "SSAT（Upper Level / Gr.8-11）|学内スコアがない場合に受験。Math・Reading・Verbal・Writing。語彙レベルが高めだよ。",
            "SSATの3つの受験方法|①会場受験（土曜・都内インター等） ②プロメトリック（御茶ノ水等・日時柔軟） ③自宅オンライン（SSAT at Home）",
            "TCK Workshopでピンポイント対策！|SSATの数学英語・語彙やMAP対策、エッセイ・面接までバイリンガル講師と個別対策できるよ！"
        ],
        "badge": "スコア送付に1〜2週間！",
        "segments": [
            ("次はみんなが一番気になる、標準学力テストの攻略法だよ！", "次はみんなが一番気になる、標準学力テストの攻略法だよ！"),
            ("注意点として、英検やトーフルのような英語力テスト単体は対象外。過去18ヶ月以内に受けた、米系の標準学力テストが必要だよ。", "注意：英検やTOEFL単体は不可！過去18ヶ月以内の標準学力テストが必要だよ。"),
            ("ここで最優先アクション！アオバでは学期ごとにマップテストやアイエスエーを実施している学年が多いんだ。", "最優先アクション：A-JISで直近18ヶ月以内にMAP TestかISAを受けているか確認しよう！"),
            ("もし学校で受けていれば、公式スコアレポートを取り寄せてアップロードするだけで条件クリア！わざわざ外部で受け直さなくていいから、まずは先生にすぐ確認しよう。", "学内スコアがあれば、公式レポートをアップロードするだけで要件クリア！"),
            ("もし学内テストがない場合は、SSATのアッパーレベルを受験するよ。都内の会場受験、御茶ノ水などのプロメトリック会場、または自宅オンライン受験から選べるんだ。", "学内テストがない場合はSSAT（Upper Level）を受験！会場・プロメトリック・自宅オンラインから選べるよ。"),
            ("SSATの公式スコア送付には1から2週間かかるから、11月から12月前半までに受験を終わらせると安心！対策はTCKワークショップのオンライン個別指導で、英語の数学用語や難しい語彙、エッセイまでまとめて対策できるよ。", "スコア送付に1〜2週間かかるので12月前半までの受験が安全！TCK Workshopで個別対策もできるよ！")
        ]
    },
    {
        "id": 6,
        "chapter": "06 / 12  生徒エッセイ攻略",
        "title": "心に響く！生徒エッセイの書き方",
        "subtitle": "250〜500ワードの英文で「自分だけのストーリー」を届けよう",
        "character": "mirai_study.png",
        "theme": "coral",
        "layout": "cards",
        "bullets": [
            "よく出る4つのテーマ|①夢中な科目・探究 ②課外活動・アート＆デザイン ③挑戦と成長（失敗の克服） ④ASIJ志望理由と貢献",
            "コツ① Show, don't tell!|「デザインが好き」だけでなく、作品制作の具体的なエピソードや工夫を描写しよう！",
            "コツ② A-JISの学びをポジティブに|IBで育んだ探究心やグローバルな視点を土台として、次の挑戦へのワクワクを語ろう。",
            "コツ③ 自分の言葉（Voice）を大切に|AI任せにせず自分の言葉で下書きして、ネイティブやTCKの先生とブラッシュアップ！"
        ],
        "badge": "12月〜1月中旬に提出",
        "segments": [
            ("つづいて、合否の大きなカギを握る生徒エッセイの書き方だよ！", "つづいて、合否の大きなカギを握る生徒エッセイの書き方だよ！"),
            ("ポータル内で、だいたい250から500ワードくらいの英文で答えるよ。テーマは、夢中になっている科目、課外活動や特技、困難を乗り越えた経験、そしてASIJに入りたい理由の4つが定番だよ。", "250〜500ワードの英文で回答。定番テーマは「興味・課外活動・挑戦と成長・ASIJ志望理由」の4つ！"),
            ("読み手の心をつかむコツは、ショー・ドント・テル！ただデザインが好きと書くのではなく、どんな課題をどうデザインで解決しようとしたか、具体的な場面を生き生きと書いてみよう。", "コツは「Show, don't tell!」具体的な創作エピソードを生き生きと描こう！"),
            ("そして、AIに丸投げするのではなく、まず自分の率直な言葉で書いてから、ネイティブの先生やTCKワークショップの講師といっしょに表現を磨くのが一番強いエッセイになるよ！", "自分の言葉で下書きして、先生といっしょに表現を磨くのが一番強いエッセイになるよ！")
        ]
    },
    {
        "id": 7,
        "chapter": "07 / 12  最強の志望理由ストーリー",
        "title": "IBからASIJへ！3本柱の合格ストーリー",
        "subtitle": "NYC Parsonsで「デザイン × ビジネス」を学ぶ夢を軸にしよう",
        "character": "mirai_celebrate.png",
        "theme": "lavender",
        "layout": "pillars",
        "bullets": [
            "柱① 明確な夢のゴール|NYC Parsons（The New School）でデザイン思考×ビジネス戦略を学び、社会課題を解決するクリエイティブ・リーダーになる！",
            "柱② APと専門科目の自由度|IB DPの網羅性も素晴らしいけれど、高校から AP Art & Design（2-D/3-D）・AP Economics・Entrepreneurship を深く柔軟に極めたい！",
            "柱③ ASIJ独自の設備＆プログラム|実社会の課題に挑む「IMPACT Program」、最新設備の「Creative Arts Design Center（CADC）」、研究力を伸ばす「AP Capstone」に惹かれた！"
        ],
        "badge": "エッセイ＆面接の核！",
        "segments": [
            ("ここがこのビデオのハイライト！IB校のアオバからアメリカ系のASIJへ転校する理由を、最強の3本柱ストーリーにまとめたよ。", "ここがハイライト！A-JIS（IB）からASIJ（米系）へ転校する最強の3本柱ストーリーだよ！"),
            ("1つ目の柱は、明確なゴール！ニューヨークのパーソンズに進学して、デザイン思考とビジネス戦略を融合させ、社会課題を解決するクリエイティブ・リーダーになりたい、という揺るがない軸だよ。", "柱①：NYC Parsonsでデザイン思考×ビジネス戦略を学び、社会課題を解決するクリエイティブ・リーダーに！"),
            ("2つ目の柱は、カリキュラムの柔軟性！IBのDPも素晴らしいけれど、高校からはAPアート・アンド・デザイン、APエコノミクス、起業家精神のクラスを自分で組み合わせて深く突き詰めたい、と伝えよう。", "柱②：高校からAP Art & Design、AP Economics、Entrepreneurshipを柔軟に深く極めたい！"),
            ("3つ目の柱は、ASIJだけの具体的なプログラム！実社会の課題に挑むインパクト・プログラムや、クリエイティブ・アーツ・デザイン・センターのメイカースペース、APキャップストーンなど、具体的な名前を出すと本気度がグッと伝わるよ！", "柱③：IMPACT Program、Creative Arts Design Center（CADC）、AP Capstoneなど具体的なリソース名を挙げよう！"),
            ("大切なのは、アオバを否定しないこと！IBで学んだ探究心が私の土台を作ってくれたからこそ、高校ではアメリカ型の専門実践にステップアップしたい、という前向きな流れが最高に好印象だよ！", "ポイント：A-JIS（IB）を否定せず、「IBの土台の上にASIJの専門性を重ねたい」と前向きに語ろう！")
        ]
    },
    {
        "id": 8,
        "chapter": "08 / 12  面談・スクリーニング対策",
        "title": "面談（Interview）で輝くポイント",
        "subtitle": "1月下旬〜2月中旬頃・調布キャンパスまたはZoomで実施",
        "character": "mirai_welcome.png",
        "theme": "mint",
        "layout": "two_col",
        "bullets": [
            "【生徒への主な質問例】|・A-JISで好きな授業やプロジェクトは？\n・デザインや創作活動への情熱について\n・ASIJで入ってみたいクラブや活動は？\n・チームで意見が割れたときどう対応する？\n★逆質問も2つ用意しよう！（CADCやIMPACTについて等）",
            "【保護者面談で確認されること】|・家庭の教育方針とASIJのミッションの一致\n・家庭内での英語コミュニケーション環境\n・通学や学校生活のサポート体制\n★コツ：暗記スピーチではなく「会話を楽しむ」リラックスした姿勢がベスト！"
        ],
        "badge": "笑顔とアイコンタクト！",
        "segments": [
            ("書類審査のあと、必要と判断された人には1月下旬から2月中旬ごろに、スクリーニング面談の招待が届くよ。", "書類審査後、1月下旬〜2月中旬頃にスクリーニング面談の招待が届く場合があるよ。"),
            ("調布キャンパスでの対面、またはズームで行われるよ。", "形式は調布キャンパスでの対面、またはZoomでのオンライン面談だよ。"),
            ("生徒向けには、アオバで好きだったプロジェクト、デザインや創作への情熱、ASIJで入りたいクラブ、チームで意見が分かれたときの振る舞いなどがよく聞かれるよ。", "生徒への質問：A-JISでの学び、デザインへの情熱、入りたいクラブ、チームワークでの対応など。"),
            ("保護者の方にも、家庭の教育理念や英語での連携体制についての確認があるよ。", "保護者の方へも、教育方針の一致や英語でのコミュニケーション環境が確認されるよ。"),
            ("面談のコツは、丸暗記した原稿を読むのではなく、アイコンタクトと笑顔で会話を楽しむこと！最後に、インパクト・プログラムやデザインスタジオについて自分から質問を2つ用意しておくと、とっても印象に残るよ！", "コツ：丸暗記せず会話を楽しもう！IMPACTやデザインスタジオについての「逆質問」を2つ用意しておくと最高！")
        ]
    },
    {
        "id": 9,
        "chapter": "09 / 12  出願カレンダー ①",
        "title": "出願カレンダー【10月〜1月】準備＆出願ラッシュ！",
        "subtitle": "今すぐ動くべきアクションを月ごとのカレンダーでチェックしよう",
        "character": "mirai_calendar.png",
        "theme": "coral",
        "layout": "calendar",
        "bullets": [
            "10月〜11月上旬|・Inquiry Form送信\n・調布キャンパスツアー予約\n・A-JISにMAP/ISA確認\n・推薦状の先生3名を検討",
            "11月中旬〜下旬 ★今ここ！|・Veracrossポータル開設\n・アカウント作成＆願書開始\n・先生3名へ推薦状依頼\n・SSAT必要なら予約・受験",
            "12月|・SSAT受験完了（必要時）\n・生徒エッセイ清書＆提出\n・過去2年分の英文成績表UP\n・出願料の支払い完了",
            "1月|・Gr.8 1学期最新成績表UP\n（Mid-Year Report Card）\n・推薦状3通の提出完了確認\n・★審査フルセット完成！"
        ],
        "badge": "★11月中旬ポータル開設！",
        "segments": [
            ("さあ、ここからは出願の段取りとスケジュールをカレンダーでいっしょに確認しよう！", "ここからは出願の段取りとスケジュールをカレンダーで確認しよう！"),
            ("まず前半戦、10月から1月までだよ。", "まずは前半戦、10月から1月までの出願ラッシュ！"),
            ("10月から11月上旬は、公式サイトからインクワイアリー・フォームを送って調布キャンパスツアーを予約。同時にアオバの先生に、マップテストやアイエスエーのスコアがあるか確認して、推薦状をお願いする先生3名をリストアップしよう。", "10〜11月上旬：Inquiry Form送信、キャンパスツアー予約、MAP/ISA確認、推薦状の先生3名をリストアップ。"),
            ("そして11月中旬から下旬、まさに今の時期！ベラクロスの出願ポータルが開設されるから、すぐアカウントを作って願書入力をスタートし、先生3名へ推薦状依頼を送ろう。SSATが必要な場合は今すぐ予約だよ！", "11月中旬〜下旬（★今ここ！）：Veracrossアカウント作成、願書開始、推薦状依頼、SSAT予約！"),
            ("12月は、生徒エッセイを完成させて、過去2年分の英文成績表とテストスコアをアップロード、出願料も支払おう。", "12月：エッセイ清書・提出、過去2年分の英文成績表とテストスコアをアップロード、出願料支払い。"),
            ("1月に1学期の最新成績表が出たらすぐ追加アップロード！これで審査フルセットが完成して、最初の審査グループに入れるよ！", "1月：1学期の最新成績表（Mid-Year Report Card）を追加提出して、審査フルセット完成！")
        ]
    },
    {
        "id": 10,
        "chapter": "10 / 12  出願カレンダー ②",
        "title": "出願カレンダー【2月〜8月】面談・合格・入学へ！",
        "subtitle": "合格通知から8月のGrade 9 新学期スタートまでの道のり",
        "character": "mirai_calendar.png",
        "theme": "sky",
        "layout": "calendar",
        "bullets": [
            "2月|・面談／スクリーニング\n（招待が来た場合）\n・A-JISの普段の授業と\n成績もしっかりキープ！",
            "2月下旬〜3月上旬|・★合否結果の通知開始！\n（ローリング審査のため\n順次結果が届くよ）",
            "3月〜4月|・合格オファー受諾\n・登録料（約30万円等）納付\n・健康診断＆予防接種提出\n・A-JISへ転校の正式連絡",
            "5月〜8月中旬|・スクールバスルート決定\n・通学シミュレーション\n・高校の履修科目を選択\n・★8月中旬 Grade 9 開始！"
        ],
        "badge": "8月中旬 新学期スタート！",
        "segments": [
            ("つづいて後半戦、2月から8月の入学までのカレンダーだよ！", "つづいて後半戦、2月から8月の入学までのカレンダーだよ！"),
            ("2月は、招待が届いた場合に面談やスクリーニングが行われる時期。この間も、アオバでの普段の授業と成績をしっかりキープすることが大切だよ。", "2月：招待があれば面談・スクリーニング実施。A-JISの普段の成績もキープしよう！"),
            ("そしてドキドキの2月下旬から3月上旬！最初のグループの合否通知が順次スタートするよ。", "2月下旬〜3月上旬：いよいよ合否結果の通知が順次スタート！"),
            ("合格が届いたら、3月から4月にかけてオファーを受諾し、約30万円の登録料などの手続きと、健康診断書や予防接種記録の提出、そしてアオバへの正式な転校連絡を進めよう。", "3月〜4月：合格オファー受諾、登録料納付、健康診断・予防接種書類の提出、A-JISへ正式連絡。"),
            ("5月から7月は、調布キャンパスへのスクールバスルートや通学時間の確認、そしてワクワクする高校の履修科目選び！", "5月〜7月：スクールバス確認、通学シミュレーション、高校の履修科目（Course Selection）を選択！"),
            ("そして8月中旬、オリエンテーションを経て、いよいよASIJグレードナインの新生活がスタートするよ！", "そして8月中旬、オリエンテーションを経ていよいよASIJ Grade 9 の新生活がスタート！")
        ]
    },
    {
        "id": 11,
        "chapter": "11 / 12  追記・大切なチェックポイント",
        "title": "通学・費用・安心のプランBも知っておこう",
        "subtitle": "家族みんなで納得して進めるための3つのプラスα情報",
        "character": "mirai_welcome.png",
        "theme": "mint",
        "layout": "cards",
        "bullets": [
            "① 調布キャンパス＆スクールバス確認|野川公園の隣にある広大なキャンパス！自宅からのバス停と朝の乗車時間を事前にシミュレーションしよう。",
            "② 費用の全体像を保護者とチェック|出願料・登録料（約30万円）・施設維持費・年間授業料・スクールバス代など、早めの資金計画で安心。",
            "③ 安心のプランB（A-JISの成績キープ！）|ASIJは人気校で倍率も高め。A-JISの成績と出席を大切にすれば、追加提出にも強く万が一ウェイトリストでも安心！"
        ],
        "badge": "家族で共有しよう",
        "segments": [
            ("ここで、出願をスムーズに進めるために追記しておきたい、3つのプラスアルファ情報だよ！", "出願をスムーズに進めるための、3つのプラスα情報もチェックしておこう！"),
            ("1つ目は、調布キャンパスへの通学。野川公園の隣にある緑豊かなキャンパスだから、スクールバスのルートや朝の通学時間を、家族で早めにシミュレーションしておこうね。", "① 調布キャンパスは野川公園の隣！スクールバスルートと朝の通学時間を事前に確認しよう。"),
            ("2つ目は、費用の確認。登録料の約30万円のほか、出願料や年間授業料、施設維持費、バス代などを保護者の方と事前に確認しておくと安心だよ。", "② 出願料・登録料（約30万円）・年間授業料・バス代などを保護者の方と事前チェック！"),
            ("3つ目は、安心のプランB。ASIJは人気の高い学校だから、もしウェイトリストになっても焦らないように、アオバでの今学期の成績と出席をしっかり大切にしよう。それが結果的にASIJ合格のいちばんの近道にもなるんだよ！", "③ A-JISの成績と出席を大切にキープすることが、合格への近道であり最強のプランB！")
        ]
    },
    {
        "id": 12,
        "chapter": "12 / 12  今日からスタート！",
        "title": "今日から始める3つのファーストアクション",
        "subtitle": "大きな夢も、小さな一歩から！ミライがずっと応援してるよ！",
        "character": "mirai_celebrate.png",
        "theme": "lavender",
        "layout": "hero",
        "bullets": [
            "Action 1：A-JISで「MAP/ISAスコア」と「過去2年の英文成績表」を確認しよう！",
            "Action 2：保護者と一緒に Veracrossポータル開設＆調布キャンパスツアー予約！",
            "Action 3：「デザイン × ビジネス」の夢ノートを作って、エッセイの種を英語で書き始めよう！"
        ],
        "badge": "You've got this! ✨",
        "segments": [
            ("最後に、今日からすぐ始められる3つのファーストアクションをまとめるよ！", "最後に、今日からすぐ始められる3つのファーストアクションをまとめるよ！"),
            ("アクション1！アオバの先生に、マップテストかアイエスエーのスコアがあるかと、過去2年分の英文成績表のもらい方を確認しよう！", "Action 1：A-JISの先生にMAP/ISAスコアと過去2年分の英文成績表を確認しよう！"),
            ("アクション2！保護者の方といっしょに、ASIJのベラクロスポータルを開いて、調布キャンパスツアーを予約しよう！", "Action 2：保護者と一緒にVeracrossポータル開設＆調布キャンパスツアーを予約しよう！"),
            ("アクション3！自分のデザインとビジネスの夢ノートを作って、エッセイに書きたいエピソードを英語でメモし始めよう！", "Action 3：「デザイン×ビジネス」の夢ノートを作って、エッセイの種を英語で書き始めよう！"),
            ("詳しいカレンダーとチェックリストは、このウェブガイドからGoogleカレンダーにも追加できるから、ぜひ家族みんなで使ってね。", "詳しいカレンダーとチェックリストは、このウェブガイドからカレンダー登録もできるよ！"),
            ("13歳の今だからこそ描ける、ワクワクする未来に向かって一歩ずつ進もう！応援してるよ！ユーヴ・ゴット・ディス！", "ワクワクする未来に向かって一歩ずつ進もう！応援してるよ！You've got this!")
        ]
    }
]


def get_audio_duration(path: str) -> float:
    out = subprocess.check_output(
        ["afinfo", path], text=True, stderr=subprocess.STDOUT
    )
    for line in out.splitlines():
        if "estimated duration:" in line:
            return float(line.split("estimated duration:")[1].strip().split()[0])
    raise RuntimeError(f"Could not parse duration for {path}")


def normalize_japanese_pronunciation(text: str) -> str:
    """Convert English acronyms to natural Japanese katakana readings for crisp TTS."""
    replacements = [
        ("A-JIS", "エイ・ジェイ・アイ・エス"),
        ("AJIS", "エイ・ジェイ・アイ・エス"),
        ("ASIJ", "エー・エス・アイ・ジェイ"),
        ("SSAT", "エス・エス・エー・ティー"),
        ("TCK", "ティー・シー・ケー"),
        ("IB", "アイ・ビー"),
        ("DP", "ディー・ピー"),
        ("AP", "エー・ピー"),
        ("AI", "エー・アイ"),
    ]
    for src, dst in replacements:
        text = text.replace(src, dst)
    return text


def resample_linear(samples, factor: float):
    """
    Smoothly resample PCM samples by `factor` (>1.0 raises both pitch and vocal-tract
    formants together naturally with zero robotic vocoder artifacts — turning an adult
    female voice into a natural, bright middle-school girl's voice!).
    """
    n_in = len(samples)
    n_out = int(n_in / factor)
    out = [0.0] * n_out
    for i in range(n_out):
        src = i * factor
        idx = int(src)
        frac = src - idx
        if idx + 1 < n_in:
            out[i] = samples[idx] * (1.0 - frac) + samples[idx + 1] * frac
        else:
            out[i] = samples[n_in - 1]
    return out


def generate_narration():
    timing = []
    current_time = 0.0
    slide_pause = 0.45
    seg_pause = 0.18
    # 1.13x raises pitch & formants by +2.1 semitones naturally (bright ~13yo middle-school girl!)
    TEEN_VOICE_FACTOR = 1.13

    all_audio_segments = []  # (resampled_float_samples, start_sec)

    for slide in SLIDES:
        slide_start = current_time
        seg_entries = []
        # Small lead-in silence for slide transition
        current_time += 0.35

        for idx, (spoken_text, caption_text) in enumerate(slide["segments"]):
            mp3_path = os.path.join(AUDIO_DIR, f"s{slide['id']:02d}_seg{idx:02d}.mp3")
            wav_path = os.path.join(AUDIO_DIR, f"s{slide['id']:02d}_seg{idx:02d}.wav")

            # Use pure, unmodified ja-JP-NanamiNeural (no pitch-shift -> maximally natural human voice!)
            spoken_clean = normalize_japanese_pronunciation(spoken_text)
            subprocess.run(
                [
                    "/tmp/tts_venv/bin/edge-tts",
                    "--voice", "ja-JP-NanamiNeural",
                    "--text", spoken_clean,
                    "--write-media", mp3_path,
                ],
                check=True,
            )
            # Convert MP3 to 44100Hz 16-bit mono PCM WAV
            subprocess.run(
                [
                    "afconvert",
                    "-f", "WAVE",
                    "-d", "LEI16@44100",
                    "-c", "1",
                    mp3_path,
                    wav_path,
                ],
                check=True,
            )
            os.remove(mp3_path)

            with wave.open(wav_path, "rb") as wf:
                raw = wf.readframes(wf.getnframes())
                raw_samples = [s / 32768.0 for s in struct.unpack(f"<{len(raw)//2}h", raw)]
            teen_samples = resample_linear(raw_samples, TEEN_VOICE_FACTOR)
            dur = len(teen_samples) / 44100.0

            seg_start = current_time
            all_audio_segments.append((teen_samples, seg_start))
            seg_entries.append({
                "start": round(seg_start, 3),
                "end": round(seg_start + dur, 3),
                "caption": caption_text,
            })
            current_time += dur + seg_pause

        current_time += slide_pause
        slide_end = current_time
        timing.append({
            "id": slide["id"],
            "chapter": slide["chapter"],
            "title": slide["title"],
            "subtitle": slide["subtitle"],
            "character": slide["character"],
            "theme": slide["theme"],
            "layout": slide["layout"],
            "bullets": slide["bullets"],
            "badge": slide["badge"],
            "start": round(slide_start, 3),
            "end": round(slide_end, 3),
            "segments": seg_entries,
        })

    total_duration = current_time + 0.8
    print(f"Total video duration: {total_duration:.2f}s ({total_duration/60:.2f} min)")

    # Mix voiceover + gentle pastel lo-fi/marimba BGM into a single stereo 44.1kHz WAV
    sr = 44100
    total_samples = int(math.ceil(total_duration * sr))
    voice_buf = [0.0] * total_samples

    for teen_samples, start_sec in all_audio_segments:
        offset = int(start_sec * sr)
        for i, s in enumerate(teen_samples):
            pos = offset + i
            if pos < total_samples:
                voice_buf[pos] += s

    # Generate gentle pastel music-box / kalimba chord progression BGM
    # Warm Major 7th pastel progression: Fmaj7 -> G6 -> Em7 -> Am7 (looping every 8s)
    chords = [
        [349.23, 440.00, 523.25, 659.25],  # Fmaj7
        [392.00, 493.88, 587.33, 659.25],  # G6
        [329.63, 392.00, 493.88, 587.33],  # Em7
        [220.00, 329.63, 392.00, 493.88],  # Am7
    ]
    beat_sec = 0.5  # 120 BPM gentle pulse
    bgm_buf = [0.0] * total_samples

    # Pre-synthesize a single 8-second loop (16 beats) for speed!
    loop_sec = 8.0
    loop_samples = int(loop_sec * sr)
    loop_buf = [0.0] * loop_samples
    for beat in range(16):
        chord = chords[beat // 4]
        note_freq = chord[beat % 4]
        bass_freq = chord[0] * 0.5
        b_start = int(beat * beat_sec * sr)
        # Pluck / kalimba envelope lasting 0.9s
        note_len = int(0.9 * sr)
        for i in range(note_len):
            t = i / sr
            env = math.exp(-t * 4.2) * min(1.0, t / 0.012)
            # Soft sine + tiny 2nd harmonic for warm music-box timbre
            val = (
                0.65 * math.sin(2.0 * math.pi * note_freq * t)
                + 0.15 * math.sin(2.0 * math.pi * note_freq * 2.0 * t) * math.exp(-t * 6.0)
            ) * env
            if beat % 4 == 0:
                bass_env = math.exp(-t * 2.2) * min(1.0, t / 0.02)
                val += 0.45 * math.sin(2.0 * math.pi * bass_freq * t) * bass_env
            pos = (b_start + i) % loop_samples
            loop_buf[pos] += val * 0.18

    # Tile loop with gentle fade-in and fade-out
    for i in range(total_samples):
        t = i / sr
        fade = 1.0
        if t < 1.5:
            fade = t / 1.5
        elif t > total_duration - 2.0:
            fade = max(0.0, (total_duration - t) / 2.0)
        bgm_buf[i] = loop_buf[i % loop_samples] * fade

    # Mix voice (0.92) + soft bgm (0.28) into stereo WAV
    mixed_wav = os.path.join(BUILD_DIR, "mixed_audio.wav")
    mixed_m4a = os.path.join(BUILD_DIR, "mixed_audio.m4a")
    out_bytes = bytearray(total_samples * 4)  # stereo 16-bit
    pack_into = struct.pack_into
    for i in range(total_samples):
        v = voice_buf[i] * 0.92
        b = bgm_buf[i] * 0.26
        val = max(-0.98, min(0.98, v + b))
        s16 = int(val * 32767.0)
        pack_into("<hh", out_bytes, i * 4, s16, s16)

    with wave.open(mixed_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(out_bytes)

    # Convert to lightweight 64kbps AAC M4A for fast muxing and <25MB GitHub upload
    subprocess.run(
        [
            "afconvert",
            "-f", "m4af",
            "-d", "aac",
            "-b", "64000",
            mixed_wav,
            mixed_m4a,
        ],
        check=True,
    )
    os.remove(mixed_wav)

    meta = {
        "total_duration": round(total_duration, 3),
        "slides": timing,
    }
    meta_path = os.path.join(BUILD_DIR, "slides_timing.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"Wrote {meta_path} and {mixed_m4a}")


if __name__ == "__main__":
    generate_narration()
