# 単位管理アプリ

React + Vite で作成した、授業ごとの成績と出席状況を管理するアプリです。

## 主な機能

- 授業を登録する
- 授業一覧を表示する
- 授業を削除する
- 出席点、テスト点、成績を計算する
- 合格・不合格を判定する
- 出席配点割合とテスト配点割合の合計が100%でない場合に警告する

## 使い方

最初に依存関係をインストールします。

```bash
npm install
```

開発サーバーを起動します。

```bash
npm run dev
```

ターミナルに表示されたURLをブラウザで開きます。

```text
http://127.0.0.1:5173/
```

## ビルド

GitHub Pagesなどに公開する前に、ビルドできるか確認できます。

```bash
npm run build
```

## ファイル構成

```text
.
├── package.json
├── index.html
├── src
│   ├── main.jsx
│   ├── App.jsx
│   ├── App.css
│   └── index.css
├── .gitignore
└── README.md
```
