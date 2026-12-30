/** What the plugin page says about the LinkDigest account. A language that is not here gets the English line. */
export const COPY = {
  title: {
    en: 'LinkDigest account',
    zh: 'LinkDigest 账号',
    ja: 'LinkDigest アカウント',
  },
  connect: {
    en: 'Connect LinkDigest',
    zh: '连接 LinkDigest',
    ja: 'LinkDigest を接続',
  },
  activation: {
    title: {
      en: 'Connect your LinkDigest account',
      zh: '连接 LinkDigest 账号',
      ja: 'LinkDigest アカウントを接続',
    },
    body: {
      en: 'The LinkDigest plugin is on. Sign in once, then paste a video or post link in a conversation and ask what it says. No account yet? Signing in creates one, normally with 5 free credits.',
      zh: 'LinkDigest 插件已开启。登录一次，之后把抖音、小红书、B站链接发到对话里，问它讲了什么就行。没有账号的话，登录就是注册，新账号一般送 5 积分。',
      ja: 'LinkDigest プラグインがオンになりました。一度ログインすれば、動画や投稿のリンクを会話に貼って内容を聞けます。アカウントがない場合は、ログインすると作成され、通常 5 クレジットが付きます。',
    },
  },
  detail: {
    disconnected: {
      en: 'Connect your account to have Douyin, Xiaohongshu, Bilibili, YouTube, TikTok and other links read in a conversation: what is said, the words on screen and in the pictures, key points. No key to copy.',
      zh: '连接账号后，对话里的抖音、小红书、B站、公众号、YouTube、TikTok 等链接就能读成文字：视频里说的话、画面和图片上的字、要点。不用复制 Key。',
      ja: 'アカウントを接続すると、Douyin、小紅書、Bilibili、YouTube、TikTok などのリンクを会話の中で文字にできます。話している内容、画面や画像の文字、要点が返ります。キーのコピーは不要です。',
    },
    waitingBrowser: {
      en: 'The LinkDigest sign-in page is open in your browser. Sign in and approve there, then come back here to see the result.',
      zh: '已在浏览器打开 LinkDigest 登录页面。登录并同意后，回到这里查看结果。',
      ja: 'ブラウザで LinkDigest のログインページを開きました。ログインして承認したら、ここに戻って結果を確認してください。',
    },
    authorizing: {
      en: 'Finishing authorization with LinkDigest.',
      zh: '正在与 LinkDigest 完成授权。',
      ja: 'LinkDigest での認可を完了しています。',
    },
    connecting: {
      en: 'Connecting to LinkDigest.',
      zh: '正在连接 LinkDigest。',
      ja: 'LinkDigest に接続しています。',
    },
    connected: {
      en: 'Paste a link in a conversation and ask what it says.',
      zh: '把链接发到对话里，直接问它讲了什么。',
      ja: '会話にリンクを貼って、内容を聞いてください。',
    },
    rejected: {
      en: 'LinkDigest no longer accepts the current authorization. Connect again.',
      zh: 'LinkDigest 不再接受当前授权，请重新连接。',
      ja: 'LinkDigest は現在の認可を受け付けなくなりました。再度接続してください。',
    },
    scope: {
      en: 'The current authorization lacks a required permission. Connect again and approve it in the browser.',
      zh: '当前授权缺少所需权限，请重新连接，并在浏览器里同意。',
      ja: '現在の認可には必要な権限が不足しています。再度接続し、ブラウザで承認してください。',
    },
  },
  signOut: {
    title: {
      en: 'Sign out of LinkDigest?',
      zh: '退出 LinkDigest 登录？',
      ja: 'LinkDigest からサインアウトしますか？',
    },
    body: {
      en: 'This deletes the LinkDigest authorization DSH saved, so conversations can no longer read links with it. Your account and credits stay. To revoke the connection on LinkDigest\'s side, open API keys on linkdigest.dev.',
      zh: '将删除 DSH 保存的 LinkDigest 授权，之后对话里不能再用它读链接。你的账号和积分不受影响。如需在 LinkDigest 一侧断开，请到 linkdigest.dev 的「API 密钥」页。',
      ja: 'DSH が保存した LinkDigest の認可を削除します。以後、会話の中でリンクを読み取れなくなります。アカウントとクレジットはそのまま残ります。LinkDigest 側で接続を取り消すには、linkdigest.dev の「API キー」を開いてください。',
    },
  },
  notice: {
    connected: {
      en: 'LinkDigest connected',
      zh: 'LinkDigest 已连接',
      ja: 'LinkDigest を接続しました',
    },
    signedOut: {
      en: 'Signed out of LinkDigest',
      zh: '已退出 LinkDigest 登录',
      ja: 'LinkDigest からサインアウトしました',
    },
  },
}
