# calibre 9.21.0 原文與正體中文說明對照

以下 691 筆可供查閱。其中 275 筆在指定畫面補譯或提供對照，另有 51 筆已由原版或既有說明提供中文。其餘 365 筆保留原文。部分訊息僅在滑鼠提示或附加說明中顯示摘要，詳細資料仍以原文為準。請使用 calibre 原有的欄名、指令、參數及搜尋語法。外掛不會把本文件載入程式的翻譯表。


## `manual/custom.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>:command:`calibredb` is the command line interface to the calibre database. It has<br>several sub-commands, documented below.<br><br>:command:`calibredb` can be used to manipulate either a calibre database<br>specified by path or a calibre :guilabel:`Content server` running either on<br>the local machine or over the internet. You can start a calibre<br>:guilabel:`Content server` using either the :command:`calibre-server`<br>program or in the main calibre program click :guilabel:`Connect/share -&gt;<br>Start Content server`. Since :command:`calibredb` can make changes to your<br>calibre libraries, you must setup authentication on the server first. There<br>are two ways to do that:<br><br>    * If you plan to connect only to a server running on the same computer,<br>      you can simply use the ``--enable-local-write`` option of the<br>      Content server, to allow any program, including calibredb, running on<br>      the local computer to make changes to your calibre data. When running<br>      the server from the main calibre program, this option is in<br>      :guilabel:`Preferences-&gt;Sharing over the net-&gt;Advanced`. Be careful though,<br>      because some browsers, primarily Firefox, allow arbitrary websites to also<br>      access local servers. If you use Firefox, it is better to setup username<br>      and password, as described below. Local Network Access restriction has<br>      still not been implemented as of Firefox v149.<br><br>    * If you want to enable access over the internet, then you should setup<br>      user accounts on the server and use the :option:`--username` and :option:`--password`<br>      options to :command:`calibredb` to give it access. You can setup<br>      user authentication for :command:`calibre-server` by using the ``--enable-auth``<br>      option and using ``--manage-users`` to create the user accounts.<br>      If you are running the server from the main calibre program, use<br>      :guilabel:`Preferences-&gt;Sharing over the net-&gt;Require username/password`.<br><br>To connect to a running Content server, pass the URL of the server to the<br>:option:`--with-library` option, see the documentation of that option for<br>details and examples.<br>    </code> | :command:`calibredb` 是 calibre 資料庫的命令列介面。下文說明各個子命令。<br><br>:command:`calibredb` 可以操作指定路徑的 calibre 資料庫，也可連接本機或網際網路上的 calibre :guilabel:`內容伺服器`。若要啟動 :guilabel:`內容伺服器`，可執行 :command:`calibre-server`，或在 calibre 主程式選擇 :guilabel:`連線／分享 -&gt; 啟動內容伺服器`。由於 :command:`calibredb` 能修改書庫，因此必須先在伺服器上設定驗證方式。可從下列兩種方式中擇一。<br><br>    * 若只連接同一台電腦上的伺服器，可使用內容伺服器的 ``--enable-local-write`` 選項，允許本機執行的所有程式（包括 calibredb）修改 calibre 資料。從 calibre 主程式啟動伺服器時，可在 :guilabel:`偏好設定 -&gt; 透過網路分享 -&gt; 進階` 找到此選項。請注意，部分瀏覽器（尤其是 Firefox）也允許任意網站存取本機伺服器。若使用 Firefox，建議依下方說明設定使用者名稱和密碼。Firefox 到第 149 版為止仍未實作本機網路存取限制。<br><br>    * 若要允許透過網際網路存取，請在伺服器上建立使用者帳號，並使用 :command:`calibredb` 的 :option:`--username` 和 :option:`--password` 選項提供登入資訊。執行 :command:`calibre-server` 時可用 ``--enable-auth`` 啟用驗證，再用 ``--manage-users`` 建立帳號。若從 calibre 主程式啟動伺服器，請選擇 :guilabel:`偏好設定 -&gt; 透過網路分享 -&gt; 需要使用者名稱和密碼`。<br><br>若要連接執行中的內容伺服器，請使用 :option:`--with-library` 選項指定伺服器網址。詳情與範例請參閱該選項的說明。<br>     |

## `ai/anthropic/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>AI services from Anthropic, the makers of the Claude family of AI models.</code> | 由開發 Claude 系列 AI 模型的 Anthropic 提供的 AI 服務。 |

## `ai/anthropic/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The most capable Claude model, for the most demanding tasks. Note that it is expensive.</code> | 功能最強的 Claude 模型，適合處理難度最高的工作。請注意，此模型費用高昂。 |
| <code>The most capable Claude model (limited availability). For the most demanding tasks. Note that it is expensive.</code> | 功能最強的 Claude 模型（僅限部分使用者使用），適合處理難度最高的工作。請注意，此模型費用高昂。 |
| <code>An older generation of the most capable Claude model, for the most demanding tasks. Note that it is expensive.</code> | 功能最強的 Claude 模型的較早版本，適合處理難度最高的工作。請注意，此模型費用高昂。 |
| <code>An older generation of the most capable Claude model (limited availability). Note that it is expensive.</code> | 功能最強的 Claude 模型的較早版本（僅限部分使用者使用）。請注意，此模型費用高昂。 |
| <code>The flagship Claude model, combining high intelligence with reasonable cost.</code> | Claude 的旗艦模型，兼具高水準的智慧與合理的費用。 |
| <code>An older generation of the flagship Claude Opus series of models.</code> | 旗艦系列 Claude Opus 的較早一代模型。 |
| <code>A fast and capable model, well suited to most everyday tasks.</code> | 速度快且功能強大，適合處理大多數日常工作。 |
| <code>An older generation of the fast and capable Claude Sonnet series of models.</code> | 快速且功能強大的 Claude Sonnet 系列較早一代模型。 |
| <code>A small and fast model for simple tasks, the cheapest of the Claude models.</code> | 體積小、速度快，適合簡單工作，是 Claude 系列中費用最低的模型。 |
| <code>Response stopped for an unknown reason: {}</code> | 回覆因不明原因中止：{} |
| <code>The AI paused this response and it could not be resumed, so it is incomplete</code> | AI 暫停了這次回覆且無法繼續，因此回覆內容不完整 |

## `ai/anthropic/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>An API key is required to use Anthropic AI</code> | 使用 Anthropic AI 需要 API 金鑰 |
| <code>Optional. Defaults to: {}</code> | 可不填。預設為 {} |
| <code>API &amp;URL:</code> | API 網址(&amp;U)： |
| <code>Model &amp;choice strategy:</code> | 模型選擇策略(&amp;C)： |
| <code>Automatic (based on model choice strategy)</code> | 自動（依模型選擇策略） |
| <code>&amp;Model:</code> | 模型(&amp;M)： |
| <code>&amp;Reasoning effort:</code> | 推理強度(&amp;R)： |
| <code>You must supply an API key to use Anthropic AI.</code> | 請提供 API 金鑰才能使用 Anthropic AI。 |

## `ai/cyoa.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Cautious</code> | 謹慎 |
| CYOA quick action kind<br><code>Bold</code> | 大膽 |
| <code>Social</code> | 交際 |
| <code>Investigate</code> | 調查 |
| <code>Chapter {}</code> | 第 {} 章 |
| <code>Let the AI decide</code> | 交由 AI 決定 |
| <code>Anime</code> | 動漫風 |
| <code>Photo realistic</code> | 照片寫實風 |
| <code>Fantasy painting</code> | 奇幻繪畫 |
| <code>Comic book</code> | 漫畫 |
| <code>Watercolor</code> | 水彩 |
| <code>Pixel art</code> | 像素藝術 |
| <code>Film noir</code> | 黑色電影 |
| <code>Long (about 400-800 words)</code> | 長篇（約 400 至 800 詞） |
| <code>Medium (about 250-450 words)</code> | 中篇（約 250 至 450 詞） |
| <code>Short (about 120-250 words)</code> | 短篇（約 120 至 250 詞） |
| <code>Grimdark</code> | 黑暗殘酷 |
| <code>Heroic</code> | 英雄史詩 |
| <code>Comedic</code> | 喜劇 |
| <code>Cozy</code> | 溫馨 |
| <code>Second person, present tense</code> | 第二人稱，現在式 |
| <code>Third person, past tense</code> | 第三人稱，過去式 |
| <code>First person, past tense</code> | 第一人稱，過去式 |
| <code>Third person, present tense</code> | 第三人稱，現在式 |

## `ai/google/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>No suitable Gemini models found</code> | 找不到適合的 Gemini 模型 |
| <code>No Gemini models capable of image generation found</code> | 找不到能產生圖片的 Gemini 模型 |
| <code>No image was returned by the model: {}</code> | 模型未傳回圖片：{} |
| <code>The model {} cannot edit existing images</code> | 模型 {} 無法編輯現有圖片 |

## `ai/google/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Image generation</code> | 圖片產生 |
| <code>Gemini (has a free tier, can also edit images)</code> | Gemini（提供免費方案，也能編輯圖片） |
| <code>&amp;Image model:</code> | 圖片模型(&amp;I)： |
| <code>You must supply an API key to use Google AI.</code> | 請提供 API 金鑰才能使用 Google AI。 |

## `ai/grok/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Grok AI services from xAI</code> | xAI 提供的 Grok AI 服務 |

## `ai/grok/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Grok models cannot edit existing images</code> | Grok 模型無法編輯現有圖片 |

## `ai/grok/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Model for &amp;text tasks:</code> | 文字工作使用的模型(&amp;T)： |
| image resolution<br><code>Standard</code> | 標準 |
| image resolution<br><code>High</code> | 高 |
| <code>Image &amp;resolution:</code> | 圖片解析度(&amp;R)： |
| <code>Automatic (the newest image model)</code> | 自動（最新的圖片模型） |
| <code>Model for i&amp;mage tasks:</code> | 圖片工作使用的模型(&amp;M)： |
| <code>You must supply an API key to use Grok.</code> | 請提供 API 金鑰才能使用 Grok。 |

## `ai/lm_studio/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>AI services from LM Studio, when you want to run AI models yourself rather than rely on a third party provider.</code> | LM Studio 提供的 AI 服務，可自行執行 AI 模型，無須依賴第三方供應商。 |

## `ai/lm_studio/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The LM Studio URL, defaults to {}</code> | LM Studio 網址，預設為 {} |
| <code>LM Studio &amp;URL:</code> | LM Studio 網址(&amp;U)： |
| <code>T&amp;emperature:</code> | 溫度(&amp;E)： |
| <code>&amp;Refresh models</code> | 重新整理模型清單(&amp;R) |
| <code> (and more)</code> |  （還有更多） |
| <code>Connection failed: {}</code> | 連線失敗：{} |
| <code>No model specified</code> | 未指定模型 |
| <code>You must specify a model ID.</code> | 請指定模型 ID。 |
| <code>Selected model: {0}</code> | 已選取的模型：{0} |

## `ai/nvidia/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Free of charge access to AI models hosted by NVIDIA</code> | 免費使用 NVIDIA 代管的 AI 模型 |

## `ai/nvidia/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>You must supply an API key to use NVIDIA.</code> | 請提供 API 金鑰才能使用 NVIDIA。 |

## `ai/ollama/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>AI services from Ollama, when you want to run AI models yourself rather than rely on a third party provider.</code> | Ollama 提供的 AI 服務，可自行執行 AI 模型，無須依賴第三方供應商。 |

## `ai/ollama/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Result was blocked for reason: {}</code> | 結果遭到封鎖，原因為 {} |

## `ai/ollama/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The Ollama URL, defaults to {}</code> | Ollama 網址，預設為 {} |
| <code>Ollama &amp;URL:</code> | Ollama 網址(&amp;U)： |
| <code>Enter name of model to use</code> | 輸入要使用的模型名稱 |
| <code>HTTP headers to send to Ollama, one per line</code> | 要傳送給 Ollama 的 HTTP 標頭，每行一個 |
| <code>HTTP &amp;Headers:</code> | HTTP 標頭(&amp;H)： |
| <code>You specify a model to use for text based tasks.</code> | 請指定文字工作要使用的模型。 |
| <code>Available models:</code> | 可用模型： |

## `ai/open_router/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>AI services from OpenRouter.ai. Allows choosing from hundreds of different AI models to query.</code> | OpenRouter.ai 提供的 AI 服務。可從數百種 AI 模型中選擇要查詢的模型。 |

## `ai/open_router/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>No free models were found for text to text generation</code> | 找不到可由文字產生文字的免費模型 |
| <code>credits</code> | 點數 |
| <code>No models capable of image generation found on OpenRouter</code> | 在 OpenRouter 上找不到能產生圖片的模型 |

## `ai/open_router/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The model to use for generating images from text</code> | 根據文字產生圖片時使用的模型 |
| <code>The model to use for text related tasks</code> | 處理文字相關工作時使用的模型 |
| <code>Choose a model</code> | 選擇模型 |
| <code>Free</code> | 免費 |
| <code>input tokens</code> | 輸入詞元 |
| <code>output tokens</code> | 輸出詞元 |
| <code>input images</code> | 輸入圖片 |
| <code>output image tokens</code> | 輸出圖片詞元 |
| <code>Created:</code> | 建立時間： |
| <code>Content moderated:</code> | 內容審查： |
| <code>Context length:</code> | 上下文長度： |
| <code>Identifier:</code> | 識別碼： |
| <code>See the model on</code> | 前往下列網站查看模型 |
| <code>Cheapest</code> | 費用最低 |
| <code>Oldest</code> | 最早推出 |
| <code>Most expensive</code> | 費用最高 |
| <code>Choose an AI model</code> | 選擇 AI 模型 |
| <code>Only &amp;free</code> | 僅顯示免費模型(&amp;F) |
| <code>Only &amp;unmoderated</code> | 僅顯示未審查內容的模型(&amp;U) |
| <code>Search for models by name</code> | 依名稱搜尋模型 |
| <code>{0} of {1} models</code> | 顯示 {0} 個模型，共 {1} 個 |
| <code>An API key is required to use OpenRouter</code> | 使用 OpenRouter 需要 API 金鑰 |
| <code>Allow usage of providers that &amp;store prompts</code> | 允許使用會儲存提示詞的供應商(&amp;S) |
| <code>Model for &amp;image tasks:</code> | 圖片工作使用的模型(&amp;I)： |

## `ai/openai/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>AI services from OpenAI</code> | OpenAI 提供的 AI 服務 |

## `ai/openai/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The response failed for an unknown reason</code> | 回覆因不明原因失敗 |

## `ai/openai/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Best quality</code> | 最佳品質 |
| <code>Cheaper and faster</code> | 較便宜且較快 |
| <code>Image model &amp;strategy:</code> | 圖片模型選擇策略(&amp;S)： |
| <code>Automatic (based on the image model strategy)</code> | 自動（依圖片模型選擇策略） |
| <code>You must supply an API key to use OpenAI.</code> | 請提供 API 金鑰才能使用 OpenAI。 |

## `ai/openai_compatible/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Generic OpenAI compatible AI services. Use this to connect calibre to self-hosted or third-party services that implement the OpenAI chat completions API.</code> | 與 OpenAI 相容的通用 AI 服務。可讓 calibre 連線至實作 OpenAI 聊天補全 API 的自架或第三方服務。 |

## `ai/openai_compatible/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>For example: {}</code> | 例如 {} |
| <code>Optional. Sent as Authorization: Bearer &lt;key&gt;</code> | 可不填。會以 Authorization: Bearer &lt;key&gt; 的形式傳送 |
| <code>HTTP &amp;headers:</code> | HTTP 標頭(&amp;H)： |
| <code>The server responded, but returned no models.</code> | 伺服器已回應，但未傳回任何模型。 |
| <code>Failed to refresh models: {}</code> | 無法重新整理模型清單：{} |
| <code>No API URL</code> | 未提供 API 網址 |

## `ai/utils.py`

| 原文 | 中文說明 |
| --- | --- |
| reasoning effort<br><code>Medium</code> | 中 |
| reasoning effort<br><code>High</code> | 高 |
| reasoning effort<br><code>Low</code> | 低 |
| model choice<br><code>Medium</code> | 中等 |
| <code>The model choice strategy controls how a model to query is chosen. Cheaper and faster models give lower quality results.</code> | 「模型選擇策略」決定如何選擇查詢使用的模型。費用較低且速度較快的模型產生的結果品質較低。 |
| image quality<br><code>Automatic</code> | 自動 |
| image quality<br><code>Low</code> | 低 |
| image quality<br><code>Medium</code> | 中 |
| image quality<br><code>High</code> | 高 |
| <code>The quality of generated images. Higher quality images cost more and take longer to generate.</code> | 產生圖片的品質。品質越高，費用越高，產生圖片所需的時間也越長。 |

## `ai/venice/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Venice AI: privacy focused, uncensored AI service</code> | Venice AI，重視隱私且不審查內容的 AI 服務 |

## `ai/venice/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>No Venice AI models found for image generation</code> | 找不到能產生圖片的 Venice AI 模型 |
| <code>Venice AI models cannot edit existing images</code> | Venice AI 模型無法編輯現有圖片 |

## `ai/venice/config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>{} per generated image</code> | 每產生一張圖片收費 {} |
| <code>Supported aspect ratios:</code> | 支援的長寬比： |
| <code>Supports reasoning:</code> | 支援推理： |
| <code>&amp;Blur adult content in generated images</code> | 將產生圖片中的成人內容模糊化(&amp;B) |
| <code>You must supply an API key to use Venice AI.</code> | 請提供 API 金鑰才能使用 Venice AI。 |

## `customize/__init__.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Content server</code> | 內容伺服器 |

## `customize/builtins.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Generate covers for the books in your calibre library using AI</code> | 使用 AI 為 calibre 書庫中的書籍製作封面 |
| <code>Share books via AirDrop on macOS</code> | 在 macOS 上透過 AirDrop 分享書籍 |

## `customize/conversion.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Specify the character encoding of the input document. If set this option will override any encoding declared by the document itself. Particularly useful for documents that do not declare an encoding or that have erroneous encoding declarations. Ignored for TXTZ input, which is always read as UTF-8.</code> | 指定輸入文件的字元編碼。設定後會取代文件本身宣告的編碼，尤其適用於未宣告編碼或編碼宣告有誤的文件。TXTZ 一律以 UTF-8 讀取，不受此選項影響。 |

## `db/backend.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The label must not end with _index, as such names are reserved for the index of a series column</code> | 欄位標籤不得以 _index 結尾，這類名稱保留給系列欄位的序號使用 |

## `db/cli/cmd_add.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog add [options] file1 file2 file3 ...<br><br>Add the specified files as books to the database. You can also specify folders, see<br>the folder related options below. Note that the options to set metadata, such as<br>--title, --authors, --tags, --languages, etc. are ignored for books added from folders.<br>To set metadata, specify the individual files instead.<br></code> | %prog add [options] file1 file2 file3 ...<br><br>將指定檔案以書籍形式加入資料庫。也可以指定資料夾，請參閱<br>下方的資料夾相關選項。從資料夾加入書籍時，會忽略設定中繼資料的選項，<br>例如 --title、--authors、--tags、--languages 等。<br>若要設定中繼資料，請逐一指定檔案。<br> |
| <code>If books with similar titles and authors are found, merge the incoming formats (files) automatically into existing book records. A value of "ignore" means duplicate formats are discarded. A value of "overwrite" means duplicate formats in the library are overwritten with the newly added files. A value of "new_record" means that if any of the incoming formats already exist in the matching book record, a new book record is created containing all the incoming formats. Incoming formats that are not already present are also added to the existing book record.</code> | 若找到書名與作者相近的書籍，自動將新加入的格式（檔案）合併至現有書籍記錄。設為「ignore」會捨棄重複的格式。設為「overwrite」會用新檔案覆寫書庫中重複的格式。設為「new_record」時，只要新加入的任一格式已存在於相符的書籍記錄中，就會建立一筆包含所有新加入格式的書籍記錄。原記錄中尚未收錄的格式也會加入原記錄。 |
| <code>Add an empty book (a book with no formats). This always creates a new book record, even if a book with the same title and authors already exists. The {0} and {1} options have no effect with {2}.</code> | 加入空白書籍（沒有任何格式的書籍）。即使已有同名且作者相同的書籍，也會建立新的書籍記錄。使用 {2} 時，{0} 和 {1} 選項無效。 |
| <code>Set the series of the added book(s). If you omit --series-index, the series number defaults to 1, replacing any series number in the file.</code> | 設定所加入書籍的系列。省略 --series-index 時，系列編號預設為 1，會取代檔案中原有的系列編號。 |
| <code>Set the series number of the added book(s). This option only takes effect when you also specify --series, even if the file already contains a series name.</code> | 設定所加入書籍的系列編號。即使檔案中已有系列名稱，也必須同時指定 --series，此選項才會生效。 |

## `db/cli/cmd_add_custom_column.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog add_custom_column [options] label name datatype<br><br>Create a custom column. label is the machine friendly name of the column. It must<br>start with a letter and contain only lower case letters, digits and underscores.<br>It must not end with _index.<br>name is the human friendly name of the column, it can contain spaces.<br>datatype is one of: {0}<br></code> | %prog add_custom_column [options] label name datatype<br><br>建立自訂欄位。label 是供程式識別的欄位名稱，<br>必須以字母開頭，且只能包含小寫字母、數字和底線。<br>名稱不得以 _index 結尾。<br>name 是供使用者閱讀的欄位名稱，可包含空格。<br>datatype 可用的值為 {0}<br> |
| <code>This column stores tag like data (i.e. multiple comma separated values). Only applies if datatype is text or composite. For text columns with is_names set in --display, the values are separated by &amp; instead, like authors.</code> | 此欄位儲存類似標籤的資料（以逗號分隔多個值）。僅適用於 datatype 為 text 或 composite 的欄位。若文字欄位在 --display 中設定了 is_names，則與作者欄位相同，改用 &amp; 分隔各值。 |

## `db/cli/cmd_add_format.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The format being added already exists for book: %(id)d, not replacing</code> | 書籍 %(id)d 已有要加入的格式，保留原檔 |

## `db/cli/cmd_annotations.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Not a supported calibre annotation collection</code> | calibre 不支援此註記集合 |
| <code>The annotation collection must contain a list of annotations</code> | 註記集合必須包含註記清單 |
| <code>Expected a highlight or bookmark</code> | 應為劃記或書籤 |
| <code>Missing or invalid source book id</code> | 缺少來源書籍 ID 或 ID 無效 |
| <code>The collection contains more than one book; export one book at a time</code> | 集合包含多本書籍，每次只能匯出一本書的註記 |
| <code>Missing or invalid format</code> | 缺少格式或格式無效 |
| <code>Invalid annotation user</code> | 註記使用者無效 |
| <code>Missing or invalid annotation identity: {}</code> | 缺少註記識別資訊或識別資訊無效：{} |
| <code>Missing annotation timestamp</code> | 缺少註記時間戳記 |
| <code>Invalid annotation field: {}</code> | 註記欄位無效：{} |
| <code>Invalid spine index</code> | 書脊索引無效 |
| <code>Invalid annotation style</code> | 註記樣式無效 |
| <code>Invalid annotation chapter titles</code> | 註記的章節標題無效 |
| <code>Invalid annotation {0}: {1}</code> | 註記 {0} 無效：{1} |
| <code>The collection contains annotations from more than one user; export the annotations of one user at a time with the --user-type and --annotation-user options</code> | 集合包含多位使用者的註記，請用 --user-type 和 --annotation-user 選項，每次只匯出一位使用者的註記 |
| <code>Book {0} has no {1} format</code> | 書籍 {0} 沒有 {1} 格式 |
| <code>No annotations with the ids: {}</code> | 找不到下列 ID 的註記：{} |
| <code>Unknown action: {}</code> | 未知的操作：{} |
| <code>You must specify a non-empty annotation search expression</code> | 請指定非空白的註記搜尋運算式 |
| <code>%prog annotations [options] [list&#124;search&#124;export&#124;import&#124;remove]<br><br>Manage the annotations, that is the highlights and bookmarks, of books, as<br>created in the calibre E-book viewer or synced from other applications.<br><br>%prog annotations list<br><br>List the annotations, with their ids. This is the default action.<br><br>%prog annotations search "search expression"<br><br>Search highlighted text, annotation notes and bookmark titles using the same<br>SQLite full text search syntax as the Browse annotations tool. Results are<br>ordered by relevance and include annotation ids, book titles and matching<br>excerpts. Use --search to restrict the books, --type to restrict the annotation<br>type, --user-type and --annotation-user to restrict the user, --no-stemming to<br>match exact word forms, or --format json for a JSON array of results including<br>the annotation data and excerpts.<br><br>%prog annotations export<br><br>Export the annotations as plain text or Markdown, grouped by book, or as JSON.<br>The JSON is the same calibre annotation collection as created by the Export<br>button in the Browse annotations tool. In it, the annotations of a book are not<br>necessarily consecutive, use their book_id to group them.<br><br>%prog annotations import BOOK_ID FORMAT FILE<br><br>Import a calibre annotation collection exported as JSON by this command or<br>the Browse annotations tool. The collection must contain annotations from<br>only one book, including the annotations of formats that are skipped. BOOK_ID is the destination book id, not the id stored in the<br>file. Only the annotations of the format FORMAT are imported, annotations of<br>other formats are skipped. FORMAT must exist in the destination book. Use the<br>same edition of the book so positions match.<br><br>Use - for FILE to read from standard input. The entire collection is<br>validated before importing. Annotations are merged with existing ones using<br>the viewer's rules: highlights are matched by UUID and bookmarks by title,<br>and the newer timestamp wins. Repeated imports do not create duplicates.<br>Unrelated annotations and reading positions are preserved.<br><br>By default annotations are imported into those of the calibre E-book viewer.<br>Use --user-type web --annotation-user USER to import them into those of a<br>Content server user instead. Exported collections record the user the<br>annotations belong to, and if the annotations of the format FORMAT in a<br>collection belong to more than one user, it is rejected. The users of<br>annotations of other formats are ignored. Use the --user-type and --annotation-user<br>options when exporting, to export the annotations of a single user.<br><br>%prog annotations remove ID ...<br><br>Permanently remove the annotations with the specified ids, as shown by list.<br></code> | %prog annotations [options] [list&#124;search&#124;export&#124;import&#124;remove]<br><br>管理書籍的註記，包括在 calibre 電子書閱讀器中建立，<br>或從其他應用程式同步的劃記和書籤。<br><br>%prog annotations list<br><br>列出註記及其 ID。這是預設操作。<br><br>%prog annotations search "search expression"<br><br>使用與「瀏覽註記」工具相同的 SQLite 全文搜尋語法，<br>搜尋劃記文字、註記中的筆記和書籤標題。結果依相關性排序，<br>包含註記 ID、書名和符合條件的摘錄。<br>可用 --search 限定書籍、--type 限定註記類型、<br>--user-type 和 --annotation-user 限定使用者、--no-stemming<br>比對完全相同的字形，或用 --format json 輸出 JSON 陣列，<br>其中包含註記資料與摘錄。<br><br>%prog annotations export<br><br>將註記依書籍分組匯出為純文字或 Markdown，也可匯出為 JSON。<br>JSON 的格式與「瀏覽註記」工具的「匯出」按鈕產生的 calibre 註記集合相同。<br>同一本書的註記在其中未必連續排列，<br>請依 book_id 分組。<br><br>%prog annotations import BOOK_ID FORMAT FILE<br><br>匯入以此指令或「瀏覽註記」工具匯出為 JSON 的 calibre 註記集合。<br>集合只能包含同一本書的註記，<br>即使略過某些格式，這些格式的註記也必須屬於同一本書。BOOK_ID 指目的書籍的 ID，<br>與檔案中儲存的 ID 無關。只會匯入 FORMAT 指定格式的註記，<br>其他格式的註記一律略過。目的書籍必須已有 FORMAT 格式。<br>請使用相同版本的書籍，讓註記位置正確對應。<br><br>若要從標準輸入讀取，請將 FILE 設為 -。匯入前會先<br>驗證整個集合。匯入時按照閱讀器的規則與現有註記合併，<br>劃記依 UUID 配對，書籤依標題配對，<br>並採用時間戳記較新的版本。重複匯入不會產生重複項目。<br>其他註記和閱讀位置會保留。<br><br>預設會將註記匯入 calibre 電子書閱讀器。<br>若要匯入內容伺服器使用者的註記，<br>請使用 --user-type web --annotation-user USER。匯出的集合會記錄<br>註記所屬的使用者。若集合中 FORMAT 指定格式的註記<br>屬於多位使用者，系統會拒絕匯入。其他格式的註記<br>所屬的使用者則不予考慮。匯出時請使用 --user-type 和 --annotation-user<br>選項，只匯出一位使用者的註記。<br><br>%prog annotations remove ID ...<br><br>依 list 顯示的 ID 永久移除指定註記。<br> |
| <code>Only list, search or export the annotations of the specified type of user. For import, the type of user to import the annotations for, the calibre E-book viewer (local) or a Content server user (web). Default for import is local.</code> | 只列出、搜尋或匯出指定使用者類型的註記。匯入時，指定註記要匯入的使用者類型，可選 calibre 電子書閱讀器（local）或內容伺服器使用者（web）。匯入時預設為 local。 |
| <code>Only list, search or export the annotations of the specified user. For import, the Content server user to import the annotations for, required with --user-type web. Note that this can be any user, not just the one used to connect to a remote library.</code> | 只列出、搜尋或匯出指定使用者的註記。匯入時，指定要接收註記的內容伺服器使用者，搭配 --user-type web 時必填。可指定任何使用者，不限於連線至遠端書庫的使用者。 |
| <code>Only list, search or export the annotations of books matching the specified book search query, for example: --search "series:Foundation"</code> | 只列出、搜尋或匯出符合指定書籍搜尋條件的書籍註記，例如 --search "series:Foundation" |
| <code>Only list, search or export annotations of the specified type, one of: {}</code> | 只列出、搜尋或匯出指定類型的註記。可選的類型為 {} |
| <code>The export format, one of: {}. For search, text or json. Default is: %default</code> | 匯出格式可選 {}。搜尋時可用 text 或 json。預設為 %default |
| <code>For search, match exact word forms instead of word stems</code> | 搜尋時比對完整的字詞形式，不按詞幹比對 |
| <code>Error: The --no-stemming option can only be used with search</code> | 錯誤：--no-stemming 選項僅限搭配 search 使用 |
| <code>Error: The --search, --type and --format options cannot be used with import</code> | 錯誤：import 不支援 --search、--type 和 --format 選項 |
| <code>Error: Specify a destination book id, format and annotation collection file</code> | 錯誤：請指定目的書籍 ID、格式和註記集合檔案 |
| <code>Error: The destination book id must be a number</code> | 錯誤：目的書籍 ID 必須是數字 |
| <code>Error: Specify --annotation-user for web annotations</code> | 錯誤：網頁版註記須指定 --annotation-user |
| <code>Error: Local annotations can only be imported for the calibre E-book viewer, use --user-type web for Content server users</code> | 錯誤：本機註記只能匯入 calibre 電子書閱讀器。內容伺服器使用者請使用 --user-type web |
| <code>Error: Failed to read annotation collection: {}</code> | 錯誤：無法讀取註記集合：{} |
| <code>{} annotations imported</code> | 已匯入 {} 筆註記 |
| <code>{} annotations unchanged, as the library already has the same or newer versions</code> | 書庫已有相同或較新的版本，{} 筆註記維持不變 |
| <code>{} annotations of other formats skipped</code> | 已略過其他格式的 {} 筆註記 |
| <code>Error: The --search and --type options cannot be used with remove, specify the ids of the annotations instead</code> | 錯誤：remove 不支援 --search 和 --type 選項，請直接指定註記 ID |
| <code>Error: The --user-type and --annotation-user options cannot be used with remove</code> | 錯誤：remove 不支援 --user-type 和 --annotation-user 選項 |
| <code>Error: You must specify the ids of the annotations to remove</code> | 錯誤：請指定要移除的註記 ID |
| <code>Error: Annotation ids must be numbers</code> | 錯誤：註記 ID 必須是數字 |
| <code>{} annotations removed</code> | 已移除 {} 筆註記 |
| <code>Error: You must specify one non-empty annotation search expression</code> | 錯誤：請指定一個非空白的註記搜尋運算式 |
| <code>Error: The search output format must be text or json</code> | 錯誤：搜尋結果的輸出格式必須為 text 或 json |
| <code>Error: Too many arguments: {}</code> | 錯誤：引數過多：{} |

## `db/cli/cmd_backup_metadata.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog backup_metadata [options]<br><br>Backup the metadata stored in the database into individual OPF files in each<br>books folder. This normally happens automatically, but you can run this<br>command to force re-generation of the OPF files, with the --all option.<br><br>Note that there is normally no need to do this, as the OPF files are backed up<br>automatically, every time metadata is changed.<br><br>If the OPF files of any books could not be written, the remaining books are<br>still processed and the command exits with a non-zero exit status.<br></code> | %prog backup_metadata [options]<br><br>將資料庫中的中繼資料備份至各書籍資料夾內<br>各自的 OPF 檔案。一般會自動備份，也可以執行此指令，<br>搭配 --all 選項強制重新產生 OPF 檔案。<br><br>通常不必執行此操作，每次變更中繼資料時，<br>系統都會自動備份 OPF 檔案。<br><br>即使有部分書籍的 OPF 檔案無法寫入，仍會處理其餘書籍，<br>然後以非零結束狀態結束指令。<br> |
| <code>Failed to back up the metadata of {} books</code> | 無法備份 {} 本書的中繼資料 |

## `db/cli/cmd_check_library.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog check_library [options]<br><br>Perform some checks on the filesystem representing a library. Reports are {0}<br><br>Before checking, the library and notes databases are vacuumed, which can take<br>some time for large libraries.<br></code> | %prog check_library [options]<br><br>檢查書庫的檔案系統。報告項目為 {0}<br><br>檢查前會先重整書庫和筆記資料庫。若書庫較大，<br>可能需要一些時間。<br> |
| <code>Comma-separated list of extensions to ignore.<br>By default, no additional file extensions are ignored</code> | 以逗號分隔要忽略的副檔名。<br>預設不額外忽略任何副檔名 |
| <code>Comma-separated list of names to ignore.<br>By default, no additional file names are ignored</code> | 以逗號分隔要忽略的名稱。<br>預設不額外忽略任何檔名 |

## `db/cli/cmd_data_files.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The data directory of the book with id {} is outside the book directory</code> | 書籍 ID {} 的資料目錄位於書籍目錄之外 |
| <code>No data file named: {}</code> | 沒有名為 {} 的資料檔案 |
| <code>Data files with a backslash in their names are not supported: {}</code> | 不支援檔名中含有反斜線的資料檔案：{} |
| <code>Invalid data file name: {0} ({1})</code> | 資料檔名無效：{0}（{1}） |
| <code>Invalid arguments for: {}</code> | {} 的引數無效 |
| <code>Cannot add data file (it may already exist): {}</code> | 無法加入資料檔案（可能已存在）：{} |
| <code>Cannot rename data file (the destination may already exist): {}</code> | 無法重新命名資料檔案（目的檔案可能已存在）：{} |
| <code>%prog data_files [options] (list&#124;add&#124;get&#124;rename&#124;remove) BOOK_ID ...<br><br>Manage the extra data files associated with a book, in local or remote libraries.<br>Names are relative to the book's data directory. Use a forward slash (/) or a<br>backslash as the separator for subdirectories. Files whose names contain a<br>literal backslash are listed, but cannot otherwise be managed.<br>E-book formats, covers and metadata.opf cannot be accessed with this command.<br>Remote libraries require an account with write access, as for other management<br>commands, and do not support accounts with per-library search restrictions.<br>With remote libraries, each file is transferred in a single request, so very<br>large files need enough memory on both the client and the server, and uploads<br>are limited by the maximum request size of the server.<br><br>%prog data_files list BOOK_ID<br><br>List file names, sizes in bytes and modification times (seconds since the Unix<br>epoch). Use --for-machine for JSON output.<br><br>%prog data_files add BOOK_ID FILE<br><br>Add a file, using its basename, or --name to specify a name or subdirectory.<br>Existing files are not replaced unless --replace is specified.<br><br>To add a file by its basename and preserve an existing file using add_format,<br>use: calibredb add_format --as-extra-data-file --dont-replace BOOK_ID FILE<br>Omitting --dont-replace allows add_format to overwrite an existing file.<br><br>%prog data_files get BOOK_ID NAME --output FILE<br><br>Save one data file to --output on the local machine. Existing output files<br>are not replaced unless --replace is specified.<br><br>%prog data_files rename BOOK_ID NAME NEW_NAME<br><br>Rename a file. Existing destinations are not replaced unless --replace is set.<br>Directories left empty by the rename are deleted.<br><br>%prog data_files remove BOOK_ID NAME<br><br>Remove a file to the operating system's recycle bin. With --permanent, delete<br>it permanently instead. For remote libraries this happens on the server.<br>Directories left empty by the removal are deleted.<br></code> | %prog data_files [options] (list&#124;add&#124;get&#124;rename&#124;remove) BOOK_ID ...<br><br>管理本機或遠端書庫中與書籍相關的附加資料檔案。<br>檔名以書籍的資料目錄為基準。子目錄的分隔符號可用斜線（/）<br>或反斜線。檔名本身含有反斜線的檔案會列出，<br>但無法進行其他管理操作。<br>此指令無法存取電子書格式、封面及 metadata.opf。<br>如同其他管理指令，遠端書庫需要具備寫入權限的帳號，<br>不支援個別書庫設有搜尋限制的帳號。<br>遠端書庫的每個檔案都透過單一要求傳輸，<br>因此用戶端和伺服器都必須有足夠的記憶體才能處理大型檔案，<br>而上傳檔案的大小也受伺服器允許的最大要求大小限制。<br><br>%prog data_files list BOOK_ID<br><br>列出檔名、大小（位元組）和修改時間（自 Unix 紀元起算的秒數）。<br>使用 --for-machine 可輸出 JSON。<br><br>%prog data_files add BOOK_ID FILE<br><br>依原檔名加入檔案，或用 --name 指定檔名或子目錄。<br>除非指定 --replace，否則不會取代現有檔案。<br><br>若要用 add_format 依原檔名加入檔案，並保留同名的現有檔案，<br>請使用 calibredb add_format --as-extra-data-file --dont-replace BOOK_ID FILE<br>省略 --dont-replace 時，add_format 可覆寫現有檔案。<br><br>%prog data_files get BOOK_ID NAME --output FILE<br><br>將一個資料檔案儲存至 --output 指定的本機位置。<br>除非指定 --replace，否則不會取代現有輸出檔案。<br><br>%prog data_files rename BOOK_ID NAME NEW_NAME<br><br>重新命名檔案。除非設定 --replace，否則不會取代現有目的檔案。<br>重新命名後變成空白的目錄會被刪除。<br><br>%prog data_files remove BOOK_ID NAME<br><br>將檔案移至作業系統的資源回收筒。若指定 --permanent，<br>則會永久刪除。遠端書庫的刪除操作會在伺服器上進行。<br>移除後變成空白的目錄會被刪除。<br> |
| <code>Output the list of files as JSON</code> | 以 JSON 格式輸出檔案清單 |
| <code>Name to use for the added file, relative to the data directory</code> | 加入檔案時使用的名稱，以資料目錄為基準 |
| <code>Local destination for the get action</code> | get 操作的本機目的位置 |
| <code>Allow replacing existing files when adding, getting or renaming</code> | 加入、取得或重新命名時，允許取代現有檔案 |
| <code>Permanently delete the data file instead of using the recycle bin</code> | 永久刪除資料檔案，不移至資源回收筒 |
| <code>The output must be a file, not a directory: {}</code> | 輸出位置必須是檔案，不能是目錄：{} |
| <code>The output file already exists: {}</code> | 輸出檔案已存在：{} |
| <code>Failed to save to {0} with error: {1}</code> | 無法儲存至 {0}，錯誤為 {1} |
| <code>Error: Incorrect number of arguments for: {}</code> | 錯誤：{} 的引數數目不正確 |
| <code>Error: The book id must be a number</code> | 錯誤：書籍 ID 必須是數字 |
| <code>Error: You must specify --output for the get action</code> | 錯誤：get 操作必須指定 --output |

## `db/cli/cmd_embed_metadata.py`

| 原文 | 中文說明 |
| --- | --- |
| <code><br>%prog embed_metadata [options] book_id<br><br>Update the metadata in the actual book files stored in the calibre library from<br>the metadata in the calibre database.  Normally, metadata is updated only when<br>exporting files from calibre, this command is useful if you want the files to<br>be updated in place. Note that different file formats support different amounts<br>of metadata. You can use the special value 'all' for book_id to update metadata<br>in all books. You can also specify many book ids separated by spaces and id ranges<br>separated by hyphens. When specifying a range, the last number in the range is<br>not included. For example: %prog embed_metadata 1 2 10-15 23 processes the ids<br>1, 2, 10 through 14 and 23. Use 10-16 to include id 15.<br><br>The "Processed" message is printed for every book, even if none of its files<br>could be updated, for example, because calibre cannot write metadata to any<br>of its formats.</code> | <br>%prog embed_metadata [options] book_id<br><br>使用 calibre 資料庫中的中繼資料，更新 calibre 書庫內<br>實際書籍檔案的中繼資料。通常只有從 calibre 匯出檔案時<br>才會更新中繼資料。若要直接更新書庫中的檔案，<br>可使用此指令。請注意，各檔案格式支援的中繼資料<br>多寡不一。將 book_id 設為特殊值 'all' 可更新<br>所有書籍的中繼資料。也可以用空格分隔多個書籍 ID，<br>或用連字號指定 ID 範圍。指定範圍時，<br>不含範圍中的最後一個數字。例如 %prog embed_metadata 1 2 10-15 23 會處理 ID<br>1、2、10 到 14 和 23。若要包含 ID 15，請使用 10-16。<br><br>每本書都會顯示「已處理」（Processed）訊息，即使沒有任何檔案<br>能夠更新也一樣。例如，calibre 可能無法將中繼資料寫入<br>該書的任何格式。 |
| <code>Only update metadata in files of the specified format. Specify it multiple times for multiple formats. By default, all formats are updated. Note that only formats for which calibre has a metadata writer are updated, other formats are silently left unchanged.</code> | 只更新指定格式檔案的中繼資料。若要更新多種格式，可多次指定此選項。預設更新所有格式。僅更新 calibre 能寫入中繼資料的格式，其他格式會維持不變，不另行通知。 |

## `db/cli/cmd_export.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog export [options] ids<br><br>Export the books specified by ids (a comma separated list) to the filesystem.<br>The export operation saves all formats of the book, its cover and metadata (in<br>an OPF file). Any extra data files associated with the book are also saved.<br>You can get id numbers from the search command. Note that if the filename<br>template produces the same path for different books, for example because of the<br>conversion of non-English characters to ASCII, the files of later books will<br>overwrite earlier ones. Include {id} in the template to avoid this.<br></code> | %prog export [options] ids<br><br>將 ids 指定的書籍（以逗號分隔的 ID 清單）匯出至檔案系統。<br>匯出時會儲存書籍的所有格式、封面和中繼資料<br>（存於 OPF 檔案中），也會儲存該書的所有附加資料檔案。<br>可用 search 指令取得 ID。請注意，若檔名範本<br>為不同書籍產生相同路徑，例如將非英文字元<br>轉換為 ASCII 所致，後匯出的書籍檔案會<br>覆寫先匯出的檔案。請在範本中加入 {id} 避免此問題。<br> |
| <code>Export all books into a single folder. Any data files associated with a book are saved into a sub-folder with the same name as the book files.</code> | 將所有書籍匯出至同一個資料夾。每本書的相關資料檔案會儲存在與該書檔名相同的子資料夾中。 |
| <code>No e-book files exported for the book {0} ({1}), as none of the requested formats are available</code> | 書籍 {0}（{1}）沒有任何指定的格式，因此未匯出電子書檔案 |

## `db/cli/cmd_fts_index.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog fts_index [options] {enable}/{disable}/{status}/{reindex}<br><br>Control the Full text search indexing process.<br><br>%prog fts_index {enable}<br><br>Turn on FTS indexing for this library.<br><br>%prog fts_index {disable}<br><br>Turn off FTS indexing for this library.<br><br>%prog fts_index {status}<br><br>Show the current indexing status.<br><br>%prog fts_index {reindex} [book_id ...]<br><br>Re-index either particular books or the entire library. To re-index<br>particular books specify the book ids as additional arguments after the<br>{reindex} command. If no book ids are specified the entire library is<br>re-indexed.<br></code> | %prog fts_index [options] {enable}/{disable}/{status}/{reindex}<br><br>控制全文搜尋索引的建立程序。<br><br>%prog fts_index {enable}<br><br>啟用此書庫的全文搜尋索引。<br><br>%prog fts_index {disable}<br><br>停用此書庫的全文搜尋索引。<br><br>%prog fts_index {status}<br><br>顯示目前的索引狀態。<br><br>%prog fts_index {reindex} [book_id ...]<br><br>為指定書籍或整個書庫重建索引。若只為部分書籍<br>重建索引，請將書籍 ID 作為額外引數，<br>列在 {reindex} 指令之後。若未指定書籍 ID，<br>則會為整個書庫重建索引。<br> |
| <code>The speed of indexing. Use fast for fast indexing using all your computers resources and slow for less resource intensive indexing. Note that the speed is reset to slow after every invocation. This option only has an effect when used together with {}.</code> | 建立索引的速度。使用 fast 可動用電腦的全部資源快速建立索引，使用 slow 則可減少資源用量。每次執行後速度都會重設為 slow。此選項僅在搭配 {} 使用時生效。 |
| <code>{0} of {1} book files indexed, {2}</code> | 已為 {0}／{1} 個書籍檔案建立索引，{2} |

## `db/cli/cmd_fts_search.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Full text searching is not enabled on this library. Use the calibredb fts_index enable --wait-for-completion command to enable it</code> | 此書庫尚未啟用全文搜尋。請執行 calibredb fts_index enable --wait-for-completion 啟用 |
| <code>{0} files out of {1} are not yet indexed, searching is disabled</code> | 共 {1} 個檔案中仍有 {0} 個尚未建立索引，搜尋功能已停用 |
| <code>%prog fts_search [options] search expression<br><br>Do a full text search on the entire library or a subset of it. If full text<br>searching is not enabled for the library, enable it first with:<br><br>    %prog fts_index enable --wait-for-completion<br><br></code> | %prog fts_search [options] search expression<br><br>在整個書庫或部分書籍中進行全文搜尋。若書庫尚未啟用<br>全文搜尋，請先執行下列指令啟用：<br><br>    %prog fts_index enable --wait-for-completion<br><br> |
| <code>Include a short snippet of the text surrounding the matches for each matching book format. A snippet may not show every occurrence of the matched words in the format. Note that this makes searching much slower.</code> | 針對每種符合條件的書籍格式，附上相符文字及其前後的一小段內容。摘錄未必會顯示相符字詞在該格式中出現的所有位置。請注意，這會大幅降低搜尋速度。 |
| <code>Restrict the searched books, either using a search expression or ids. For example: ids:1,2,3 to restrict by ids or search:tag:foo to restrict to books having the tag foo.</code> | 使用搜尋運算式或 ID 限定要搜尋的書籍。例如 ids:1,2,3 會依 ID 限定書籍，search:tag:foo 則只搜尋標有 foo 的書籍。 |
| <code>The format to output the search results in. Either "text" for plain text or "json" for JSON output.</code> | 搜尋結果的輸出格式。使用「text」輸出純文字，使用「json」輸出 JSON。 |
| <code>How much of the library must be indexed before searching is allowed, as a percentage. Defaults to 90</code> | 允許搜尋前，書庫必須已建立索引的百分比。預設為 90 |

## `db/cli/cmd_items.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>No item named {0} found in the field {1}</code> | 欄位 {1} 中找不到名為 {0} 的項目 |
| <code>The new name must not be empty</code> | 新名稱不得空白 |
| <code>Authors cannot be removed, rename them instead</code> | 無法移除作者，請改為重新命名 |
| <code>The field {0} is not supported. Supported fields are: {1}</code> | 不支援欄位 {0}。支援的欄位為 {1} |
| <code>%prog items [options] (rename&#124;remove) FIELD ITEM ...<br><br>Rename or remove items such as authors, tags, series and publishers in all<br>books, the same as the Manage authors, tags, etc. actions in the calibre<br>interface. FIELD is the lookup name of the field, for example: authors, tags,<br>series, publisher or #mycolumn. Items are matched case insensitively.<br><br>%prog items rename FIELD ITEM NEW_NAME<br><br>Rename an item. If an item named NEW_NAME already exists, the two items are<br>merged. For fields that contain multiple values, NEW_NAME can contain more<br>than one value, separated by the separator for the field, for example a comma<br>for tags. The item is then replaced by all the values. When renaming a series<br>to the name of an existing series, the books being moved into the existing<br>series may get new series numbers, depending on the series_index_auto_increment<br>tweak. By default, they are numbered after the highest existing number in the<br>series. When renaming an author, the author sort of the affected books is<br>recalculated, replacing any custom author sort values.<br><br>%prog items remove FIELD ITEM [ITEM ...]<br><br>Remove one or more items from all books. Authors cannot be removed.<br></code> | %prog items [options] (rename&#124;remove) FIELD ITEM ...<br><br>重新命名或移除所有書籍中的作者、標籤、系列和出版社等項目，<br>與 calibre 介面中管理作者、標籤等項目的操作相同。<br>FIELD 是欄位的查詢名稱，例如 authors、tags、<br>series、publisher 或 #mycolumn。比對項目時不區分大小寫。<br><br>%prog items rename FIELD ITEM NEW_NAME<br><br>重新命名項目。若已有名為 NEW_NAME 的項目，<br>兩個項目會合併。若欄位可包含多個值，NEW_NAME 可以<br>包含多個值，以該欄位的分隔符號分隔，例如標籤<br>以逗號分隔。原項目會由所有指定的值取代。將系列<br>改為現有的系列名稱時，移入該系列的書籍<br>可能會獲得新的系列編號，取決於 series_index_auto_increment<br>微調設定。預設會接續該系列現有的最大編號<br>依序編號。重新命名作者時，會重新計算受影響書籍的<br>作者排序值，取代所有自訂的作者排序值。<br><br>%prog items remove FIELD ITEM [ITEM ...]<br><br>從所有書籍中移除一或多個項目。無法移除作者。<br> |
| <code>Only change books that match the specified search expression, for example: {}. Note that an item has a single spelling across the library, so if the new name differs only in case from an existing item, the case is changed for all books that have that item and they are included in the count of changed books.</code> | 僅變更符合指定搜尋運算式的書籍，例如 {}。同一項目在整個書庫中只能有一種拼法。若新名稱與現有項目僅大小寫不同，所有包含該項目的書籍都會變更大小寫，並計入變更的書籍總數。 |
| <code>Error: You must specify a field, the name of an item and its new name</code> | 錯誤：請指定欄位、項目名稱及新名稱 |
| <code>Error: You must specify a field and the names of one or more items</code> | 錯誤：請指定欄位及一或多個項目的名稱 |
| <code>One book changed</code> | 已變更 1 本書 |
| <code>{} books changed</code> | 已變更 {} 本書 |

## `db/cli/cmd_list.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>No template specified</code> | 未指定範本 |
| <code>Template not allowed</code> | 不允許使用範本 |
| <code>The use of templates is disallowed when connecting to remote servers for security reasons</code> | 基於安全考量，連線至遠端伺服器時不允許使用範本 |
| <code>You must provide a template</code> | 請提供範本 |
| <code>The field by which to sort the results. You can specify multiple fields by separating them with commas.<br>Available fields: {0}<br>Default: {1}. In addition to the builtin fields above, custom fields are also available as *field_name, for example, for a custom field #rating, use the name: *rating</code> | 用來排序結果的欄位。可用逗號分隔多個欄位。<br>可用欄位：{0}<br>預設值：{1}。除上述內建欄位外，也可用 *field_name 指定自訂欄位。例如，自訂欄位 #rating 請使用 *rating |
| <code>The prefix for all file paths, replacing the path to the library folder. Default is the absolute path to the library folder. Ignored when connecting to a calibre server.</code> | 所有檔案路徑的前置字串，用來取代書庫資料夾的路徑。預設為書庫資料夾的絕對路徑。連線至 calibre 伺服器時會忽略此選項。 |
| <code>The template to run if "{}" or "{}" is in the field list. This option requires a local library path. Using it when connecting to a calibre server causes the command to exit with an error. Default: None</code> | 欄位清單中包含「{}」或「{}」時要執行的範本。此選項需要本機書庫路徑。連線至 calibre 伺服器時若使用此選項，指令會回報錯誤並結束。預設值為 None |
| <code>Path to a file containing the template to run if "{}" or "{}" is in the field list. This option requires a local library path. Using it when connecting to a calibre server causes the command to exit with an error. Default: None</code> | 含有範本的檔案路徑。欄位清單中包含「{}」或「{}」時會執行此範本。此選項需要本機書庫路徑。連線至 calibre 伺服器時若使用此選項，指令會回報錯誤並結束。預設值為 None |
| <code>Heading for the template column. Default: %default. This option is ignored if the option {} is set</code> | 範本欄位的標題。預設值為 %default。若已設定 {} 選項，則忽略此選項 |

## `db/cli/cmd_list_categories.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog list_categories [options]<br><br>Produce a report of the category information in the database. The<br>information is the equivalent of what is shown in the Tag browser, except<br>that user categories and saved searches are not included. To list saved<br>searches, use the saved_searches command.<br></code> | %prog list_categories [options]<br><br>產生資料庫中的分類資訊報告。<br>報告內容與標籤瀏覽器中顯示的資訊相同，<br>但不含使用者分類及已儲存的搜尋。若要列出已儲存的搜尋，<br>請使用 saved_searches 指令。<br> |
| <code>Comma-separated list of category lookup names. User categories and saved searches are not supported. Default: all supported categories</code> | 以逗號分隔的分類查詢名稱清單。不支援使用者分類和已儲存的搜尋。預設為所有支援的分類 |

## `db/cli/cmd_notes.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The field {0} does not support notes. Fields that support notes are: {1}</code> | 欄位 {0} 不支援筆記。支援筆記的欄位為 {1} |
| <code>Cannot import notes from files on the server, send the HTML instead</code> | 無法從伺服器上的檔案匯入筆記，請直接傳送 HTML |
| <code>%prog notes [options] [list&#124;search&#124;show&#124;set&#124;remove]<br><br>Manage the notes attached to items such as authors, series, tags and<br>publishers. FIELD is the lookup name of the field, for example: authors,<br>series, tags, publisher or #mycolumn. ITEM is the name of the item, for<br>example the name of an author. Items are matched case insensitively.<br><br>%prog notes list [FIELD]<br><br>List the items that have notes, optionally only those in the specified field.<br>This is the default action.<br><br>%prog notes search "search expression"<br><br>%prog notes search --field authors "search expression"<br><br>Search the text of notes using the same SQLite full text search syntax as<br>the Browse notes tool in calibre. Print the field, item name and an excerpt<br>for each match. Use --field to search only the notes in a particular field.<br><br>%prog notes show FIELD ITEM<br><br>Print the note for an item as Markdown formatted text, or with --as-html as<br>an HTML document with any images embedded, suitable for use with set.<br><br>%prog notes set FIELD ITEM FILE<br><br>Replace the note for an item with the contents of an HTML file. Use - to<br>read the HTML from standard input. Images embedded as base64-encoded data:<br>URLs are added to the note for both local and remote libraries. When using a<br>local library and reading from a file, images in the folder containing the<br>file or in its sub-folders, referenced by paths relative to the file, are added<br>as well. Images outside that folder are not added. To include them, embed them<br>as data: URLs or move them into the folder.<br><br>%prog notes remove FIELD ITEM<br><br>Remove the note for an item.<br></code> | %prog notes [options] [list&#124;search&#124;show&#124;set&#124;remove]<br><br>管理附加在作者、系列、標籤和出版社等<br>項目上的筆記。FIELD 是欄位的查詢名稱，例如 authors、<br>series、tags、publisher 或 #mycolumn。ITEM 是項目名稱，<br>例如作者姓名。比對項目時不區分大小寫。<br><br>%prog notes list [FIELD]<br><br>列出附有筆記的項目，可選擇只列出指定欄位的項目。<br>這是預設操作。<br><br>%prog notes search "search expression"<br><br>%prog notes search --field authors "search expression"<br><br>使用與 calibre「瀏覽筆記」工具相同的 SQLite 全文搜尋語法，<br>搜尋筆記文字。每筆相符結果會列出欄位、項目名稱和摘錄。<br>使用 --field 可只搜尋特定欄位的筆記。<br><br>%prog notes show FIELD ITEM<br><br>以 Markdown 格式的文字列出項目筆記，也可用 --as-html<br>輸出內嵌圖片的 HTML 文件，供 set 指令使用。<br><br>%prog notes set FIELD ITEM FILE<br><br>以 HTML 檔案的內容取代項目筆記。使用 - 可從<br>標準輸入讀取 HTML。以 Base64 編碼的 data: 網址<br>內嵌的圖片，會加入本機或遠端書庫的筆記中。使用本機書庫<br>並從檔案讀取時，若圖片位於該檔案所在的資料夾<br>或其子資料夾，且以相對於該檔案的路徑參照，<br>也會一併加入。此資料夾以外的圖片不會加入。若要加入，<br>請用 data: 網址內嵌圖片或將圖片移入資料夾。<br><br>%prog notes remove FIELD ITEM<br><br>移除項目的筆記。<br> |
| <code>When searching notes, restrict the search to this field, for example: authors, tags or #mycolumn</code> | 搜尋筆記時，僅搜尋此欄位，例如 authors、tags 或 #mycolumn |
| <code>When showing a note, output it as HTML instead of Markdown formatted text</code> | 顯示筆記時輸出 HTML，不使用 Markdown 格式的文字 |
| <code>Error: The --field option can only be used with search</code> | 錯誤：--field 選項僅限搭配 search 使用 |
| <code>Error: You must specify one non-empty search expression</code> | 錯誤：請指定一個非空白的搜尋運算式 |
| <code>Error: The --as-html option cannot be used with search</code> | 錯誤：search 不支援 --as-html 選項 |
| <code>Error: You can specify at most one field to list</code> | 錯誤：最多只能指定一個要列出的欄位 |
| <code>Error: You must specify a field and the name of an item</code> | 錯誤：請指定欄位及項目名稱 |
| <code>Error: You must specify the file to read the note from</code> | 錯誤：請指定要讀取筆記的檔案 |
| <code>Error: Failed to read the note from {0} with error: {1}</code> | 錯誤：無法從 {0} 讀取筆記，錯誤為 {1} |

## `db/cli/cmd_remove.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Do not use the trash bin</code> | 不使用垃圾桶 |

## `db/cli/cmd_restore_database.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog restore_database [options]<br><br>Restore this database from the metadata stored in OPF files in each<br>folder of the calibre library. This is useful if your metadata.db file<br>has been corrupted.<br><br>WARNING: This command completely regenerates your database. You will lose<br>all stored per-book conversion settings and custom recipes. Library preferences<br>such as saved searches, user categories and plugboards are restored from the<br>metadata_db_prefs_backup.json file in the library folder, which the calibre<br>program updates when it shuts down. Changes made after that backup was written, or all<br>such preferences if no usable backup exists, will be lost. Restored metadata<br>will only be as accurate as what is found in the OPF files.<br><br>The exit status is 0 if the restore succeeded, 1 if it failed completely and<br>2 if the database was restored but some books or other data could not be.<br>    </code> | %prog restore_database [options]<br><br>從 calibre 書庫各資料夾中的 OPF 檔案所儲存的中繼資料<br>還原此資料庫。若 metadata.db 檔案已損毀，<br>可使用此指令。<br><br>警告：此指令會完全重建資料庫。您將失去<br>所有依書籍儲存的轉換設定和自訂新聞來源配方。已儲存的搜尋、<br>使用者分類和中繼資料轉接板等書庫偏好設定，會從書庫資料夾中的<br>metadata_db_prefs_backup.json 檔案還原。calibre 會在關閉時<br>更新此檔案。寫入此備份後所做的變更會遺失。若沒有可用的備份，<br>所有這類偏好設定都會遺失。還原的中繼資料是否正確，<br>取決於 OPF 檔案中的內容。<br><br>結束狀態為 0 代表還原成功，1 代表完全失敗，<br>2 代表資料庫已還原，但部分書籍或其他資料無法還原。<br>     |

## `db/cli/cmd_saved_searches.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Templates are not allowed in search expressions</code> | 搜尋運算式中不允許使用範本 |
| <code>%prog saved_searches [options] [list&#124;add&#124;remove]<br><br>Manage the saved searches stored in this database.<br><br>%prog saved_searches list<br><br>List the saved searches, the default action.<br><br>%prog saved_searches add search_name search_expression<br><br>Add a saved search with the specified expression. If a saved search<br>with that name already exists, it is replaced. Quote the search expression<br>if it contains spaces, for example:<br><br>    %prog saved_searches add pick 'title:Amber or title:Blue'<br><br>%prog saved_searches remove search_name<br><br>Remove the saved search.<br>    </code> | %prog saved_searches [options] [list&#124;add&#124;remove]<br><br>管理此資料庫中已儲存的搜尋。<br><br>%prog saved_searches list<br><br>列出已儲存的搜尋。這是預設操作。<br><br>%prog saved_searches add search_name search_expression<br><br>以指定的運算式新增已儲存的搜尋。若已有同名的<br>搜尋，則會取代原搜尋。若搜尋運算式中含有空格，<br>請用引號括住，例如：<br><br>    %prog saved_searches add pick 'title:Amber or title:Blue'<br><br>%prog saved_searches remove search_name<br><br>移除已儲存的搜尋。<br>     |
| <code>Error: Too many arguments: {}. Quote the search string if it contains spaces</code> | 錯誤：引數過多：{}。若搜尋字串中有空格，請用引號括住 |
| <code>Error: Saved search names cannot contain " (quote) characters</code> | 錯誤：已儲存的搜尋名稱不得包含 "（雙引號）字元 |

## `db/cli/cmd_search.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog search [options] search expression<br><br>Search the library for the specified search term, returning a comma separated<br>list of book ids matching the search expression. The output format is useful<br>to feed into other commands that accept a list of ids as input.<br><br>The search expression can be anything from calibre's powerful search query<br>language, for example:<br><br>    %prog search {0}<br></code> | %prog search [options] search expression<br><br>在書庫中搜尋指定字詞，傳回符合搜尋運算式的書籍 ID 清單，<br>各 ID 以逗號分隔。這種輸出格式可直接傳給<br>接受 ID 清單作為輸入的其他指令。<br><br>搜尋運算式支援 calibre 搜尋查詢語言的所有語法，<br>例如：<br><br>    %prog search {0}<br> |

## `db/cli/cmd_set_custom.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>{0} is not a valid value for the column {1}. Valid values: {2}</code> | {0} 不是欄位 {1} 的有效值。有效值為 {2} |
| <code>%prog set_custom [options] column id value<br><br>Set the value of a custom column for the book identified by id.<br>You can get a list of ids using the search command.<br>You can get a list of custom column names using the custom_columns<br>command. Note that for rating columns, the value is a number from 0 to 10,<br>in units of half stars, so to set a rating of three stars use 6. This is<br>different from the set_metadata command, which uses a number of stars from<br>0 to 5. For columns that store multiple values, separate the values with<br>commas, or with &amp; for columns that store names, like authors. For series<br>columns, you can specify the series index in square brackets after the series<br>name, for example: "Series name [5]". If you do not, the index is calculated<br>using the preferences for series numbering, which means that setting the same<br>series again can change it.<br>    </code> | %prog set_custom [options] column id value<br><br>設定指定 ID 書籍的自訂欄位值。<br>可用 search 指令取得 ID 清單。<br>可用 custom_columns 指令取得自訂欄位<br>名稱清單。請注意，評分欄位的值為 0 到 10 的數字，<br>以半顆星為單位，因此三星請填 6。<br>set_metadata 指令則使用 0 到 5<br>的星數。若欄位可儲存多個值，請以逗號<br>分隔各值，作者等儲存姓名的欄位則用 &amp; 分隔。系列<br>欄位可在系列名稱後用方括號指定系列編號，<br>例如 "Series name [5]"。若未指定，系統會<br>依系列編號偏好設定計算，因此再次設定同一系列時，<br>編號可能會改變。<br>     |

## `db/cli/cmd_set_metadata.py`

| 原文 | 中文說明 |
| --- | --- |
| <code><br>%prog set_metadata [options] book_id [/path/to/metadata.opf]<br><br>Set the metadata stored in the calibre database for the book identified by<br>book_id from the OPF file metadata.opf. book_id is a book id number from the<br>search command. You can get a quick feel for the OPF format by using the<br>--as-opf switch to the show_metadata command. You can also set the metadata of<br>individual fields with the --field option. If you use the --field option, there<br>is no need to specify an OPF file. If you specify both, the metadata from the<br>OPF file is applied first and then the specified fields override it.<br></code> | <br>%prog set_metadata [options] book_id [/path/to/metadata.opf]<br><br>從 OPF 檔案 metadata.opf 讀取中繼資料，設定 calibre 資料庫中<br>由 book_id 指定的書籍中繼資料。book_id 是用 search<br>指令取得的書籍 ID。若想快速瞭解 OPF 格式，請使用<br>show_metadata 指令搭配 --as-opf 選項。也可以使用<br>--field 選項設定個別欄位的中繼資料。使用 --field 選項時，<br>不必指定 OPF 檔案。若同時指定兩者，會先套用<br>OPF 檔案中的中繼資料，再以指定的欄位值覆寫。<br> |
| <code>The field to set. Format is field_name:value, for example: {0} tags:tag1,tag2. Use {1} to get a list of all field names. You can specify this option multiple times to set multiple fields. Note: For languages you must use the ISO639 language codes (e.g. en or eng for English, fr or fra for French and so on). For identifiers, the syntax is {0} {2}. For boolean (yes/no) fields use true and false or yes and no. For rating fields use a number of stars from 0 to 5, note that this is different from the set_custom command.</code> | 要設定的欄位。格式為 field_name:value，例如 {0} tags:tag1,tag2。使用 {1} 可取得所有欄位名稱的清單。可多次指定此選項來設定多個欄位。請注意，語言必須使用 ISO639 語言代碼（例如英文用 en 或 eng，法文用 fr 或 fra 等）。識別碼的語法為 {0} {2}。布林（是／否）欄位請使用 true 和 false 或 yes 和 no。評分欄位請使用 0 到 5 的星數，這與 set_custom 指令不同。 |
| <code>{} is not a known field</code> | 未知的欄位：{} |
| <code>The cover file %s does not exist</code> | 封面檔案 %s 不存在 |
| <code>The value {!r} is not a valid series index</code> | {!r} 不是有效的系列編號 |

## `db/cli/cmd_trash.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>{}: The book no longer exists, its formats cannot be restored</code> | {}：書籍已不存在，無法還原其格式 |
| <code>No entries in the trash bin for the books: {}</code> | 垃圾桶中沒有下列書籍的項目：{} |
| <code>%prog trash [options] (list&#124;restore&#124;delete&#124;empty) [ids]<br><br>Manage the books and formats that have been removed and placed in the trash bin.<br>Entries in the trash bin are permanently deleted automatically after some days.<br>ids is a comma separated list of book ids, as for the remove command, for<br>example: 23,34,57-85 (when specifying a range, the last number in the range is<br>not included).<br><br>%prog trash list<br><br>List the removed books and formats, most recently removed first, with the<br>times they were removed in local time. Removed formats of books that no longer<br>exist are marked as not restorable, they can only be deleted. With<br>--for-machine, the times are in UTC.<br><br>%prog trash restore ids<br><br>Restore removed books, or with --formats, all the removed formats of books.<br>If a book already has a format with the same name as a restored format, the<br>existing file is replaced without confirmation and is not placed in the trash<br>bin.<br><br>%prog trash delete ids<br><br>Permanently delete entries from the trash bin.<br><br>%prog trash empty<br><br>Permanently delete everything in the trash bin.<br></code> | %prog trash [options] (list&#124;restore&#124;delete&#124;empty) [ids]<br><br>管理已移除並移至垃圾桶的書籍和格式。<br>垃圾桶中的項目會在數天後自動永久刪除。<br>如同 remove 指令，ids 是以逗號分隔的書籍 ID 清單，<br>例如 23,34,57-85（指定範圍時，<br>不含範圍中的最後一個數字）。<br><br>%prog trash list<br><br>列出已移除的書籍和格式，最近移除的排在最前面，<br>並以當地時間顯示移除時間。若原書籍已不存在，<br>其已移除的格式會標示為無法還原，只能刪除。若指定<br>--for-machine，時間則以 UTC 表示。<br><br>%prog trash restore ids<br><br>還原已移除的書籍，或搭配 --formats 還原書籍所有已移除的格式。<br>若書籍已有與還原格式同名的格式，系統會<br>直接取代現有檔案，不會要求確認，也不會將原有檔案<br>移至垃圾桶。<br><br>%prog trash delete ids<br><br>永久刪除垃圾桶中的指定項目。<br><br>%prog trash empty<br><br>永久刪除垃圾桶中的所有項目。<br> |
| <code>Act on the removed formats of the specified books, instead of on removed books</code> | 處理指定書籍中已移除的格式，不處理已移除的整本書籍 |
| <code>Generate output for the list action in JSON format, which is more suitable for machine parsing</code> | 以方便程式解析的 JSON 格式輸出 list 操作的結果 |
| <code>Error: The --formats option cannot be used with the {} action</code> | 錯誤：--formats 選項無法搭配 {} 操作使用 |
| <code>The trash bin has been emptied</code> | 垃圾桶已清空 |
| <code>(not restorable)</code> | （無法還原） |
| <code>Error: You must specify the ids of the books</code> | 錯誤：請指定書籍 ID |
| <code>Error: Book ids must be numbers</code> | 錯誤：書籍 ID 必須是數字 |
| <code>One entry permanently deleted</code> | 已永久刪除 1 個項目 |
| <code>{} entries permanently deleted</code> | 已永久刪除 {} 個項目 |
| <code>Failed to delete:</code> | 無法刪除： |
| <code>The formats of one book restored</code> | 已還原 1 本書的格式 |
| <code>The formats of {} books restored</code> | 已還原 {} 本書的格式 |
| <code>One book restored</code> | 已還原 1 本書 |
| <code>{} books restored</code> | 已還原 {} 本書 |
| <code>Failed to restore:</code> | 無法還原： |

## `db/cli/cmd_virtual_libraries.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>A Virtual library named {} already exists</code> | 名為 {} 的虛擬書庫已存在 |
| <code>No Virtual library named: {}</code> | 沒有名為 {} 的虛擬書庫 |
| <code>No Virtual libraries named: {}</code> | 找不到下列名稱的虛擬書庫：{} |
| <code>%prog virtual_libraries [options] [list&#124;add&#124;rename&#124;remove]<br><br>Manage the Virtual libraries of this library. A Virtual library is a search<br>that behaves as though the library contains only the books it matches. To list<br>or search the books in a Virtual library, use: calibredb search 'vl:"name"'<br><br>%prog virtual_libraries list<br><br>List the Virtual libraries, with their searches and number of books. This is the<br>default action.<br><br>%prog virtual_libraries add name search_expression<br><br>Create a Virtual library from a search.<br><br>%prog virtual_libraries rename name new_name<br><br>Rename a Virtual library. The searches of other Virtual libraries that refer to<br>it with vl: still use the old name, update them using the add action with the<br>--replace option.<br><br>%prog virtual_libraries remove name ...<br><br>Remove Virtual libraries, the books in them are not changed.<br></code> | %prog virtual_libraries [options] [list&#124;add&#124;rename&#124;remove]<br><br>管理此書庫的虛擬書庫。虛擬書庫以搜尋條件限定範圍，<br>使用時如同書庫中只包含符合條件的書籍。若要列出<br>或搜尋虛擬書庫中的書籍，請使用 calibredb search 'vl:"name"'<br><br>%prog virtual_libraries list<br><br>列出虛擬書庫、搜尋條件和書籍數量。<br>這是預設操作。<br><br>%prog virtual_libraries add name search_expression<br><br>以搜尋條件建立虛擬書庫。<br><br>%prog virtual_libraries rename name new_name<br><br>重新命名虛擬書庫。其他虛擬書庫的搜尋條件若以 vl: 參照<br>此書庫，仍會使用舊名稱。請用 add 操作搭配<br>--replace 選項加以更新。<br><br>%prog virtual_libraries remove name ...<br><br>移除虛擬書庫，不變更其中的書籍。<br> |
| <code>Replace the search of an existing Virtual library with the same name when adding</code> | 新增時取代現有同名虛擬書庫的搜尋條件 |
| <code>Generate output in JSON format, which is more suitable for machine parsing. Only affects the list action, the other actions do not produce JSON output.</code> | 以方便程式解析的 JSON 格式輸出。僅影響 list 操作，其他操作不會輸出 JSON。 |
| <code>Error: A Virtual library name cannot begin with "*"</code> | 錯誤：虛擬書庫名稱不得以「*」開頭 |
| <code>invalid search</code> | 搜尋條件無效 |
| <code>Error: You must specify a name and a search expression</code> | 錯誤：請指定名稱及搜尋運算式 |
| <code>Error: The name and search expression must not be empty</code> | 錯誤：名稱及搜尋運算式不得空白 |
| <code>Virtual library {0} added, with one book</code> | 已新增虛擬書庫 {0}，共 1 本書 |
| <code>Virtual library {0} added, with {1} books</code> | 已新增虛擬書庫 {0}，共 {1} 本書 |
| <code>Error: You must specify the name of the Virtual library and its new name</code> | 錯誤：請指定虛擬書庫名稱及新名稱 |
| <code>Error: The new name must not be empty</code> | 錯誤：新名稱不得空白 |
| <code>Error: You must specify the names of the Virtual libraries to remove</code> | 錯誤：請指定要移除的虛擬書庫名稱 |
| <code>One Virtual library removed</code> | 已移除 1 個虛擬書庫 |
| <code>{} Virtual libraries removed</code> | 已移除 {} 個虛擬書庫 |

## `db/cli/main.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Path to the calibre library. Default is to use the path stored in the settings. You can also connect to a calibre Content server to perform actions on remote libraries. To do so use a URL of the form: {1} for example, {2}. library_id is the library id of the library you want to connect to on the Content server. You can use the special library_id value of - to get a list of library ids available on the server. For details on how to setup access via a Content server, see {0}.</code> | calibre 書庫的路徑。預設使用設定中儲存的路徑。也可連線至 calibre 內容伺服器操作遠端書庫。請使用格式為 {1} 的網址，例如 {2}。library_id 是要連線的內容伺服器上的書庫 ID。將 library_id 設為特殊值 - 可取得伺服器上可用的書庫 ID 清單。若要瞭解如何設定透過內容伺服器存取書庫，請參閱 {0}。 |
| <code>Error: You must specify a command from the list above</code> | 錯誤：請從上方清單中指定一項指令 |

## `db/cli/utils.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Error: You must specify an action, one of: {}</code> | 錯誤：請指定下列其中一項操作：{} |
| <code>Error: Action {0} not recognized, must be one of: {1}</code> | 錯誤：無法辨識操作 {0}，請選擇下列其中一項：{1} |
| <code>Error: The option {0} cannot be used with {1}</code> | 錯誤：選項 {0} 不能與 {1} 同時使用 |

## `db/fts/pool.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Extracting text from the {0} file of size {1} took too long</code> | 從大小為 {1} 的 {0} 檔案擷取文字耗時過久 |

## `db/notes/connect.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Failed to read from document for {path} with error: {error}</code> | 無法讀取 {path} 的文件，錯誤為 {error} |
| <code>Failed to parse document for: {0} with error: {1}</code> | 無法剖析 {0} 的文件，錯誤為 {1} |
| <code>The item {old_item_val} does not exist in the {field} column in the restored database, its notes will be restored if the item is created again</code> | 還原後的資料庫中，{field} 欄位沒有 {old_item_val} 這個項目。若重新建立此項目，系統會還原其筆記 |
| <code>Some resources for {} were missing</code> | 缺少 {} 的部分資源 |
| <code>Failed to set note for {path} with error: {error}</code> | 無法設定 {path} 的筆記，錯誤為 {error} |
| <code>Failed to preserve the notes for {path} with error: {error}</code> | 無法保留 {path} 的筆記，錯誤為 {error} |

## `db/search.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Invalid regular expression: {!r} with error: {}</code> | 無效的正規表示式：{!r}，錯誤為 {} |
| <code>lastmonth</code> | 上個月 |
| <code>thisyear</code> | 今年 |
| <code>lastyear</code> | 去年 |
| <code>monthsago</code> | 個月前 |
| <code>yearsago</code> | 年前 |
| <code>Date out of range: {0}</code> | 日期超出範圍：{0} |
| <code>Non-numeric value in column {0}: {1}</code> | 欄位 {0} 含有非數值資料：{1} |

## `debug.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>{0}<br><br>Various command line interfaces useful for debugging calibre. With no options,<br>this command starts an embedded Python interpreter. You can also run the main<br>calibre GUI, the calibre E-book viewer and the calibre editor in debug mode.<br><br>It also contains interfaces to various bits of calibre that do not have<br>dedicated command line tools, such as font subsetting, the E-book diff tool and so<br>on.<br><br>You can also use %prog to run standalone scripts. To do that use it like this:<br><br>    {1}<br><br>Everything after the -- is passed to the script. You can also use calibre-debug<br>as a shebang in scripts, like this:<br><br>    {2}<br></code> | {0}<br><br>提供多種用於 calibre 除錯的命令列介面。未指定選項時會啟動內建的 Python 直譯器。也可用除錯模式執行 calibre 主視窗、電子書閱讀器和電子書編輯器。<br><br>還可使用沒有專屬命令列工具的功能，例如精簡字型或比對電子書。<br><br>若要用 %prog 執行獨立指令碼，請使用下列方式。<br><br>    {1}<br><br>-- 後面的所有內容都會傳給指令碼。也可以在指令碼首行用 calibre-debug 指定直譯器，例如<br><br>    {2}<br> |
| <code>Run the GUI with debugging enabled. Debug output is printed to stdout and stderr. To pass command line arguments use -- followed by the arguments, for example: calibre-debug -g -- /path/to/ebook</code> | 以除錯模式啟動主視窗。除錯訊息會寫入標準輸出和標準錯誤。若要傳入命令列參數，請將參數放在 -- 之後，例如 calibre-debug -g -- /path/to/ebook |
| <code>Don't run with the DEBUG flag set</code> | 執行時不要設定 DEBUG 旗標 |
| <code>Run the E-book viewer in debug mode. As with -g use -- to pass command line arguments.</code> | 以除錯模式啟動電子書閱讀器。與 -g 相同，請用 -- 傳入命令列參數。 |
| <code>Launch the calibre "Edit book" tool in debug mode. As with -g use -- to pass command line arguments.</code> | 以除錯模式啟動 calibre 電子書編輯器。與 -g 相同，請用 -- 傳入命令列參數。 |
| <code>Explode the book into the specified folder.<br>Usage: -x file.epub output_dir<br>Unpacks the book into the specified folder for editing. The files depend on the input format. For EPUB, AZW3 and HTMLZ files, these are HTML files and metadata, which you can edit using standard HTML editing tools. For DOCX files, edit the WordprocessingML in word/document.xml. Use an empty folder, as when imploding, all files in the folder are included in the book, even ones the book does not reference.</code> | 將書籍解開至指定資料夾。<br>用法為 -x file.epub output_dir<br>解開後即可編輯，檔案種類取決於輸入格式。EPUB、AZW3 和 HTMLZ 會解出 HTML 檔案與中繼資料，可用一般的 HTML 編輯工具修改。DOCX 請編輯 word/document.xml 中的 WordprocessingML。請使用空白資料夾，重新封裝時會納入資料夾內的所有檔案，即使書籍沒有引用也一樣。 |
| <code>Implode a previously exploded book.<br>Usage: -i output_dir file.epub<br>Imports the book from the files in output_dir which must have been created by a previous call to --explode-book. Be sure to specify the same file type as was used when exploding. Note that all files in output_dir are included in the book.</code> | 重新封裝先前解開的書籍。<br>用法為 -i output_dir file.epub<br>從先前用 --explode-book 建立的 output_dir 匯入檔案。請指定與解開時相同的檔案類型。output_dir 中的所有檔案都會納入書籍。 |
| <code>Export all calibre data (books/settings/plugins). Normally, you will be asked for the export folder and the libraries to export. You can also specify them as command line arguments to skip the questions. Use absolute paths for the export folder and libraries. The special keyword "all" can be used to export all libraries. Examples:<br><br>  calibre-debug --export-all-calibre-data  # for interactive use<br>  calibre-debug --export-all-calibre-data /path/to/empty/export/folder /path/to/library/folder1 /path/to/library2<br>  calibre-debug --export-all-calibre-data /export/folder all  # export all known libraries</code> | 匯出所有 calibre 資料（書籍、設定和外掛）。通常會詢問匯出資料夾和要匯出的書庫，也可直接透過命令列參數指定，略過詢問。匯出資料夾和書庫都必須使用絕對路徑。使用關鍵字 all 可匯出所有書庫。<br><br>  calibre-debug --export-all-calibre-data  # 互動模式<br>  calibre-debug --export-all-calibre-data /path/to/empty/export/folder /path/to/library/folder1 /path/to/library2<br>  calibre-debug --export-all-calibre-data /export/folder all  # 匯出所有已知書庫 |
| <code>Verify every file in a folder exported by calibre, without restoring it. Checks archive parts and file checksums. Returns a nonzero exit status on error</code> | 逐一驗證 calibre 匯出資料夾中的檔案，不還原資料。檢查封存檔的各個分卷和檔案檢查碼。發生錯誤時傳回非零的結束狀態碼 |
| <code>Run a plugin that provides a command line interface. For example:<br>calibre-debug -r "Plugin name" -- file1 --option1<br>Everything after the -- will be passed to the plugin as arguments.</code> | 執行提供命令列介面的外掛。例如<br>calibre-debug -r "外掛名稱" -- file1 --option1<br>-- 後面的所有內容都會以參數傳給外掛。 |
| <code>Run the named test(s). Use the special value "all" to run all tests. If the test name starts with a period it is assumed to be a module name. If the test name starts with @ it is assumed to be a category name.</code> | 執行指定的測試。使用 all 可執行全部測試。名稱以句點開頭時視為模組名稱，以 @ 開頭時視為類別名稱。 |
| <code>Convert the specified EPUB file to KEPUB without doing a full conversion. This is what the Kobo driver does when sending files to the device. The output is saved next to the input, for example, book.epub is converted to book.kepub.epub. An existing output file is replaced.</code> | 直接將指定的 EPUB 轉成 KEPUB，省略完整的轉換流程。Kobo 驅動程式傳送書籍時也採用此方式。輸出檔會存放在原檔旁，例如 book.epub 會轉為 book.kepub.epub。已有同名檔案時會覆寫。 |
| <code>Convert the specified KEPUB file to EPUB without doing a full conversion. This is what the Kobo driver does when importing files from the device. The output is saved next to the input, for example, book.kepub.epub is converted to book.epub. An existing output file is replaced.</code> | 直接將指定的 KEPUB 轉成 EPUB，省略完整的轉換流程。Kobo 驅動程式匯入書籍時也採用此方式。輸出檔會存放在原檔旁，例如 book.kepub.epub 會轉為 book.epub。已有同名檔案時會覆寫。 |
| <code>Clear the calibre cache folder and delete the downloaded Camoufox browser and browserforge data, if any. A Camoufox browser provided by the system is never deleted.</code> | 清除 calibre 快取資料夾，並刪除已下載的 Camoufox 瀏覽器及 browserforge 資料（如有）。保留系統提供的 Camoufox 瀏覽器。 |
| <code>Specify only the exported data folder with --verify-calibre-data</code> | 使用 --verify-calibre-data 時只需指定匯出的資料夾 |
| <code>The exported data folder must not be empty</code> | 匯出的資料夾不得為空 |

## `devices/kobo/driver.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The Kobo database is corrupted - See details</code> | Kobo 資料庫已損毀，請查看詳細資料 |
| <code>Processing book: {0} by {1}</code> | 正在處理書籍《{0}》，作者為 {1} |

## `devices/kobo/kobotouch_config.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Hyphenation</code> | 斷字 |
| <code>Modify CSS of books sent to the device</code> | 修改傳送至裝置的書籍 CSS |
| <code>All models</code> | 所有型號 |
| <code>&amp;Clear all CSS</code> | 清除所有 CSS(&amp;C) |
| <code>Use Kobo viewer for EPUB books</code> | 使用 Kobo 閱讀器開啟 EPUB 書籍 |
| <code>Template to decide conversion:</code> | 判斷是否轉換的範本： |
| <code>Enable/disable hyphenation in KEPUB books</code> | 啟用或停用 KEPUB 書籍的斷字功能 |
| <code>Turn off all hyphenation</code> | 完全停用斷字 |
| <code>Minimum word length to hyphenate</code> | 允許斷字的最短單字長度 |
| <code>Minimum characters before hyphens</code> | 連字號前的最少字元數 |
| <code>Minimum characters after hyphens</code> | 連字號後的最少字元數 |
| <code>Maximum consecutive hyphenated lines</code> | 最多連續斷字行數 |
| <code>Delete empty collections</code> | 刪除空的收藏集 |
| <code>Force series ID</code> | 強制統一系列識別碼 |
| <code>Series number template:</code> | 系列編號範本： |
| <code>Upper estimate</code> | 預估上限 |
| <code>Upper:</code> | 上限： |
| <code>Lower estimate</code> | 預估下限 |
| <code>Lower:</code> | 下限： |
| <code>Invalid template for {0}</code> | {0} 的範本無效 |

## `devices/mtp/driver.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Transferring {0} to device ({1} of {2})</code> | 正在傳送 {0} 至裝置（已傳送 {1}，共 {2}） |

## `devices/nook/driver.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>B&amp;N Nook Color</code> | B&amp;N Nook Color |

## `ebooks/conversion/cli.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Recipe specific options. Syntax is option_name:value. For example: {example}. Can be specified multiple times to set different options. To see a list of all available options for a recipe, use {list}.</code> | 新聞來源配方專用的選項。語法為 option_name:value，例如 {example}。可多次指定以設定不同選項。使用 {list} 可查看該配方所有可用的選項。 |
| <code>Disable the following action:</code> | 停用下列操作： |
| <code>Modify the document text and structure using user defined patterns. The rules from %(file)s are run first, in the order they appear in the file. Then the numbered rules are run in the order 3, 2, 1, regardless of their position on the command line. Each rule acts on the result of the preceding rules.</code> | 以使用者定義的模式修改文件文字和結構。先依序執行 %(file)s 中的規則，再依 3、2、1 的順序執行編號規則，不受指令列中的位置影響。每項規則都會套用至前面規則的處理結果。 |

## `ebooks/conversion/plugins/epub_input.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Cover image</code> | 封面圖片 |

## `ebooks/conversion/plugins/html_output.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Table of contents</code> | 目錄 |
| <code>No table of contents present</code> | 沒有目錄 |
| <code>begin to read</code> | 開始閱讀 |
| <code>start</code> | 開始 |
| <code>previous page</code> | 上一頁 |
| <code>next page</code> | 下一頁 |

## `ebooks/conversion/plugins/recipe_input.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Recipe specific options.</code> | 新聞來源配方專用的選項。 |
| <code>specific options:</code> | 專用選項： |
| <code>has no recipe specific options</code> | 沒有配方專用的選項 |

## `ebooks/conversion/plugins/txt_input.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Use Markdown's internal smartypants parser</code> | 使用 Markdown 內建的 smartypants 剖析器 |
| <code>Use the Textile markup language</code> | 使用 Textile 標記語言 |

## `ebooks/conversion/plugins/txt_output.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Textile formatted text</code> | Textile 格式的文字 |

## `ebooks/conversion/plumber.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The rating must be between 0.5 and 5. Ignoring</code> | 評分必須介於 0.5 到 5 之間。已忽略 |

## `ebooks/html/to_zip.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Character encoding for the input HTML files. Common choices include: utf-8, cp1252, cp1251 and latin1.</code> | 輸入 HTML 檔案的字元編碼。常用選項包括 utf-8、cp1252、cp1251 和 latin1。 |

## `ebooks/html_transform_rules.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The specified HTML snippet is inserted after the opening tag. Note that only valid HTML snippets can be used without unclosed tags</code> | 在起始標籤之後插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤 |
| <code>The specified HTML snippet is inserted before the closing tag. Note that only valid HTML snippets can be used without unclosed tags</code> | 在結束標籤之前插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤 |
| <code>The specified HTML snippet is inserted before the opening tag. Note that only valid HTML snippets can be used without unclosed tags</code> | 在起始標籤之前插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤 |
| <code>The specified HTML snippet is inserted after the closing tag. Note that only valid HTML snippets can be used without unclosed tags</code> | 在結束標籤之後插入指定的 HTML 片段。只能使用有效的 HTML 片段，不得含有未閉合的標籤 |
| <code>Action must have both:</code> | 操作必須同時包含以下兩項： |
| <code>{} depends on user interaction or generated content, so it cannot match anything in a document</code> | {} 取決於使用者互動或動態產生的內容，無法比對文件中的任何項目 |
| <code>has class</code> | 具有類別 |
| <code>does not have class</code> | 不具有類別 |
| <code>You must specify a value for the tag to match</code> | 請指定要比對的標籤值 |
| <code>No actions</code> | 沒有操作 |
| <code>The rule has no actions</code> | 此規則沒有任何操作 |
| <code>Invalid action</code> | 無效的操作 |
| <code>No tag found in: {}. The tag specification must be of the form &lt;tag&gt; for example: &lt;p&gt;</code> | 在 {} 中找不到標籤。標籤須以 &lt;tag&gt; 形式指定，例如 &lt;p&gt; |
| <code>If the tag {match_type} {query}</code> | 若標籤 {match_type} {query} |

## `ebooks/lrf/meta.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog [options] mybook.lrf<br><br>Show/edit the metadata in an LRF file.<br><br></code> | %prog [options] mybook.lrf<br><br>顯示或編輯 LRF 檔案中的中繼資料。<br><br> |

## `ebooks/metadata/archive.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Extract common e-book formats from archive files (ZIP/RAR/7z). Also try to autodetect if they are actually CBZ/CBR/CB7 files.</code> | 從壓縮檔（ZIP/RAR/7z）中擷取常見的電子書格式，並嘗試自動偵測這些壓縮檔是否實為 CBZ/CBR/CB7 檔案。 |

## `ebooks/metadata/book/render.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Click to browse to: {}</code> | 按一下以瀏覽：{} |
| <code>Author search links are disabled</code> | 已停用作者搜尋連結 |
| <code>Show notes for: {}</code> | 顯示 {} 的筆記 |
| <code>Book files</code> | 書籍檔案 |
| <code>Click to see books with {0}: {1} (derived from {2})</code> | 按一下以查看 {0} 為 {1} 的書籍（衍生自 {2}） |

## `ebooks/metadata/cli.py`

| 原文 | 中文說明 |
| --- | --- |
| <code><br>Read/Write metadata from/to e-book files.<br><br>Supported formats for reading metadata: {0}<br><br>Supported formats for writing metadata: {1}<br><br>Different file types support different kinds of metadata. If you try to set<br>some metadata on a file type that does not support it, the metadata will be<br>silently ignored.<br><br>To remove the comments, publisher, series, rating, tags, book producer,<br>language or published date from a file, set them to an empty value, for<br>example: --tags "". Not all file types support removing every field.<br><br>Note that if an OPF file with the same base name as the e-book file is present<br>in the same folder, for example book.opf next to book.epub, the metadata from<br>it takes precedence over the metadata embedded in the e-book file. This applies<br>when writing metadata as well, so changing one field can cause metadata from<br>that OPF file to be written into the e-book file. To read or edit only the<br>embedded metadata, work on a copy of the e-book file in a folder without the<br>matching OPF file.<br></code> | <br>讀取或寫入電子書檔案中的中繼資料。<br><br>支援讀取中繼資料的格式：{0}<br><br>支援寫入中繼資料的格式：{1}<br><br>不同檔案類型支援的中繼資料種類不同。若嘗試在不支援某項<br>中繼資料的檔案類型中設定該項資料，系統會直接略過，<br>不另行通知。<br><br>若要移除檔案中的評論、出版社、系列、評分、標籤、書籍製作者、<br>語言或出版日期，請將對應欄位設為空值，<br>例如 --tags ""。並非所有檔案類型都支援移除每個欄位。<br><br>若電子書旁有主檔名相同的 OPF 檔案，<br>例如 book.epub 旁有 book.opf，系統會優先使用 OPF 檔案中的<br>中繼資料，再使用電子書檔案中內嵌的中繼資料。寫入中繼資料時<br>也適用此規則，因此變更一個欄位，就可能將該 OPF 檔案中的<br>中繼資料寫入電子書檔案。若只想讀取或編輯內嵌的中繼資料，<br>請將電子書檔案複製到沒有對應 OPF 檔案的資料夾，<br>再對該副本操作。<br> |
| <code>Set the identifiers for the book, can be specified multiple times. For example: --identifier uri:{} --identifier isbn:12345 To remove an identifier, specify no value, --identifier isbn: Note that for EPUB files, an identifier marked as the package identifier cannot be removed.</code> | 設定書籍的識別碼，可多次指定。例如 --identifier uri:{} --identifier isbn:12345。若要移除識別碼，請將值留空，例如 --identifier isbn:。請注意，EPUB 檔案中標示為套件識別碼的項目無法移除。 |
| <code>Get the cover from the e-book and save it as the specified file. If the e-book has no cover, a message is printed and the specified file is not created or modified.</code> | 從電子書中取得封面，並儲存為指定的檔案。若電子書沒有封面，會顯示訊息，且不會建立或修改指定的檔案。 |
| <code>For formats like EPUB that use a "default cover" of the first page rendered, disallow such default covers</code> | 對於 EPUB 等以第一頁呈現結果作為「預設封面」的格式，禁止使用這類預設封面 |
| <code>Read metadata from the specified OPF file and use it to set metadata in the e-book. Metadata specified on the command line will override metadata read from the OPF file. Note that tags from the OPF file are merged with the existing tags in the e-book. To replace the existing tags, specify the complete list of tags with --tags as well.</code> | 從指定的 OPF 檔案讀取中繼資料，並用來設定電子書的中繼資料。指令列上指定的中繼資料會覆寫從 OPF 檔案讀取的值。請注意，OPF 檔案中的標籤會與電子書的現有標籤合併。若要取代現有標籤，請同時使用 --tags 指定完整的標籤清單。 |
| <code>The rating must be a number, not: {}</code> | 評分必須是數字，輸入的值為 {} |
| <code>The rating must be between 0.5 and 5, not: {}</code> | 評分必須介於 0.5 到 5 之間，輸入的值為 {} |

## `ebooks/metadata/sources/amazon.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>India</code> | 印度 |
| <code>DuckDuckGo search and Google cache</code> | DuckDuckGo 搜尋與 Google 快取 |
| <code>Amazon blocks attempts to download metadata from its servers by anything other than a web browser. So calibre uses a web browser running in the background to search Amazon for books. Alternately, calibre can use a search engine to find books on Amazon. Choose the option you prefer. Choosing the server automatically uses the web browser, falling back to a search engine if the browser cannot be used.</code> | Amazon 會封鎖網頁瀏覽器以外的程式從其伺服器下載中繼資料，因此 calibre 會在背景執行網頁瀏覽器，從 Amazon 搜尋書籍。您也可以選擇讓 calibre 透過搜尋引擎尋找 Amazon 上的書籍。若選擇自動決定伺服器，會優先使用網頁瀏覽器，無法使用時再改用搜尋引擎。 |

## `ebooks/metadata/sources/cli.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog [options]<br><br>Fetch book metadata from online sources. You must specify at least one<br>of title, authors, ISBN or another identifier supported by the metadata source.<br></code> | %prog [options]<br><br>從線上來源擷取書籍中繼資料。請至少指定書名、作者、<br>ISBN 或中繼資料來源支援的其他識別碼其中一項。<br> |

## `ebooks/oeb/polish/images.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Skipping conversion of {0} as {1} already exists</code> | {1} 已存在，略過 {0} 的轉換 |
| <code>{0} converted to {1} [{2} {5} {3}, {4:.1%} reduction]</code> | 已將 {0} 轉換為 {1} [{2} {5} {3}，減少 {4:.1%}] |
| <code>Skipping animated GIF {0}: converting it to {1} would lose the animation</code> | 略過 GIF 動畫 {0}，因為轉換為 {1} 會失去動畫效果 |
| <code>{0} compressed from {1} to {2} [{3:.1%} reduction]</code> | 已將 {0} 從 {1} 壓縮至 {2} [減少 {3:.1%}] |
| <code>PNG conversion: {0} file converted, total size changed from {1} to {2} [{3:.1%} reduction]</code> | PNG 轉換：已轉換 {0} 個檔案，總大小從 {1} 變為 {2} [減少 {3:.1%}] |
| <code>PNG conversion: {0} files converted, total size changed from {1} to {2} [{3:.1%} reduction]</code> | PNG 轉換：已轉換 {0} 個檔案，總大小從 {1} 變為 {2} [減少 {3:.1%}] |
| <code>PNG conversion: {0} file converted, no size change</code> | PNG 轉換：已轉換 {0} 個檔案，大小不變 |
| <code>PNG conversion: {0} files converted, no size change</code> | PNG 轉換：已轉換 {0} 個檔案，大小不變 |
| <code>Total image filesize increased from {0} to {1} [{2:.1%} increase, {3} images changed]</code> | 圖片檔案總大小從 {0} 增至 {1} [增加 {2:.1%}，已變更 {3} 張圖片] |
| <code>Failed to parse the SVG image {}, not removing any images, as it might reference them</code> | 無法剖析 SVG 圖片 {}。該圖片可能參照其他圖片，因此不移除任何圖片 |
| <code>No unused images found</code> | 找不到未使用的圖片 |
| <code>Removing unused image: {}</code> | 正在移除未使用的圖片：{} |
| <code>Removed one unused image</code> | 已移除 1 張未使用的圖片 |
| <code>Removed {} unused images</code> | 已移除 {} 張未使用的圖片 |

## `ebooks/oeb/polish/main.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>&lt;p&gt;Embed all fonts that are referenced in the document and are not already embedded.<br>This will scan your computer for the fonts, and if they are found, they will be<br>embedded into the document. Note that only the first font in a list of fonts<br>in the font-family CSS property is embedded. If that font is not found, the<br>fallback fonts later in the list are not embedded.&lt;/p&gt;<br>&lt;p&gt;Please ensure that you have the proper license for embedding the fonts used in this document.&lt;/p&gt;<br></code> | &lt;p&gt;嵌入文件中所有已參照但尚未嵌入的字型。<br>calibre 會在電腦上搜尋這些字型，找到後就會<br>嵌入文件中。請注意，CSS 的 font-family 屬性若列出多個字型，<br>只會嵌入第一個字型。如果找不到該字型，<br>也不會嵌入清單中後續的備用字型。&lt;/p&gt;<br>&lt;p&gt;請確認您已取得適當授權，可嵌入這份文件使用的字型。&lt;/p&gt;<br> |
| <code>&lt;p&gt;Remove all unused CSS rules from stylesheets and &amp;lt;style&amp;gt; tags. Some books<br>created from production templates can have a large number of extra CSS rules<br>that don't match any actual content. These extra rules can slow down readers<br>that need to parse them all. Stylesheets that are not referenced by any file in<br>the book are removed entirely.&lt;/p&gt;<br></code> | &lt;p&gt;移除樣式表和 &amp;lt;style&amp;gt; 標籤中所有未使用的 CSS 規則。有些書籍<br>是以製作範本建立的，可能含有大量多餘的 CSS 規則，<br>與書中任何內容都不相符。閱讀器必須剖析這些規則，<br>因而可能變慢。如果書中沒有任何檔案<br>參照某個樣式表，就會將該樣式表整份移除。&lt;/p&gt;<br> |
| <code>&lt;p&gt;Upgrade the internal structures of the book, if possible. For instance,<br>upgrades EPUB 2 books to EPUB 3 books. When upgrading to EPUB 3, the legacy<br>NCX Table of Contents is removed, as it is replaced by an EPUB 3 navigation<br>document. To keep the NCX for older readers, use the Upgrade book internals<br>tool in the calibre book editor instead.&lt;/p&gt;<br></code> | &lt;p&gt;盡可能升級書籍的內部結構。例如，<br>將 EPUB 2 書籍升級為 EPUB 3。升級至 EPUB 3 時，<br>會移除舊版 NCX 目錄，改用 EPUB 3 導覽文件。<br>若要為舊版閱讀器保留 NCX，請改用 calibre<br>電子書編輯器中的「升級書籍內部結構」工具。&lt;/p&gt;<br> |
| <code>&lt;p&gt;Add soft hyphens to all words in the book. This allows the book to be rendered<br>better when the text is justified, in readers that do not support hyphenation.<br>Words are only hyphenated if a hyphenation dictionary is available for their<br>language, which is the language of the book unless specified in the text with the<br>lang attribute. Text in some tags, such as pre and code, is not hyphenated.&lt;/p&gt;<br></code> | &lt;p&gt;在書中所有單字加入軟連字號。這樣即使閱讀器不支援<br>自動斷字，也能改善文字左右對齊時的排版。<br>只有在該語言有斷字字典可用時，才會為單字斷字。<br>預設採用書籍的語言，也可在內文中使用<br>lang 屬性另行指定。pre、code 等標籤中的文字不會斷字。&lt;/p&gt;<br> |
| <code>&lt;p&gt;Remove soft hyphens from all text in the HTML files of the book.<br>Attribute values, such as the alt text of images, and text in other files,<br>such as SVG images, metadata and the NCX Table of Contents, are not changed.&lt;/p&gt;<br></code> | &lt;p&gt;移除書中 HTML 檔案所有文字裡的軟連字號。<br>屬性值（例如圖片的替代文字）和其他檔案中的文字<br>（例如 SVG 圖片、中繼資料及 NCX 目錄）都會維持原樣。&lt;/p&gt;<br> |
| <code>&lt;p&gt;Download external resources such as images, stylesheets, etc. that point to URLs instead of files in the book.<br>All such resources will be downloaded and added to the book so that the book no longer references any external resources.<br>&lt;/p&gt;<br></code> | &lt;p&gt;下載以網址參照的外部資源，例如圖片和樣式表，這些資源原本不在書中。<br>所有這類資源都會下載並加入書中，讓書籍不再參照任何外部資源。<br>&lt;/p&gt;<br> |
| <code>&lt;p&gt;Clean up the internals of the book. This performs the following actions:&lt;/p&gt;<br>&lt;ul&gt;<br>&lt;li&gt;Fix any errors in the HTML markup of all HTML files in the book, such as unclosed tags.<br>This is the same as the &lt;i&gt;Fix HTML - all files&lt;/i&gt; tool in the calibre e-book editor.&lt;/li&gt;<br>&lt;li&gt;Remove all images that are not referenced by any HTML file in the book or by<br>any stylesheet used by those files. The cover image and images that are pages of the book,<br>such as SVG files in the spine, are always kept, along with the images they reference.&lt;/li&gt;<br>&lt;li&gt;Check the book for errors and automatically fix all errors that can be fixed automatically.<br>This is the same as running &lt;i&gt;Check book&lt;/i&gt; in the calibre e-book editor and then<br>using &lt;i&gt;Try to fix all fixable errors automatically&lt;/i&gt;. Rules that you have chosen<br>to skip in the &lt;i&gt;Check book&lt;/i&gt; tool of the editor are skipped here as well.<br>Errors that cannot be fixed automatically are listed in the report.&lt;/li&gt;<br>&lt;li&gt;Beautify (pretty print) all HTML, CSS and XML files in the book, making them easier to read<br>and edit. This is the same as the &lt;i&gt;Beautify all files&lt;/i&gt; tool in the calibre e-book editor.&lt;/li&gt;<br>&lt;/ul&gt;<br>&lt;p&gt;Note that unlike the other actions, this re-formats the code of the<br>book and can rename files, so it changes the internals of the book a lot more.&lt;/p&gt;<br></code> | &lt;p&gt;清理書籍內部結構。會執行下列操作。&lt;/p&gt;<br>&lt;ul&gt;<br>&lt;li&gt;修正書中所有 HTML 檔案的標記錯誤，例如未關閉的標籤。<br>這與 calibre 電子書編輯器的&lt;i&gt;修正所有檔案的 HTML&lt;/i&gt; 工具相同。&lt;/li&gt;<br>&lt;li&gt;移除書中所有 HTML 檔案和這些檔案所用的樣式表<br>都未參照的圖片。封面圖片和作為書頁的圖片（例如閱讀順序中的 SVG 檔案）<br>及其參照的圖片一律保留。&lt;/li&gt;<br>&lt;li&gt;檢查書籍中的錯誤，並自動修正所有可自動修正的錯誤。<br>這與在 calibre 電子書編輯器執行&lt;i&gt;檢查書籍&lt;/i&gt;後，<br>再使用&lt;i&gt;嘗試自動修正所有可修正的錯誤&lt;/i&gt;相同。在編輯器<br>&lt;i&gt;檢查書籍&lt;/i&gt;工具中選擇略過的規則，這裡也會略過。<br>無法自動修正的錯誤會列在報告中。&lt;/li&gt;<br>&lt;li&gt;美化書中所有 HTML、CSS 和 XML 檔案的排版，方便閱讀<br>及編輯。這與 calibre 電子書編輯器的&lt;i&gt;美化所有檔案&lt;/i&gt;工具相同。&lt;/li&gt;<br>&lt;/ul&gt;<br>&lt;p&gt;請注意，這項操作還會重新編排書籍的程式碼，<br>也可能重新命名檔案，因此對書籍內部結構的影響遠大於其他操作。&lt;/p&gt;<br> |
| <code>Downloading one external resource</code> | 正在下載 1 項外部資源 |
| <code>Downloading {} external resources</code> | 正在下載 {} 項外部資源 |
| <code>Successfully downloaded all resources</code> | 已成功下載所有資源 |
| <code>Failed to download some resources, see details below:</code> | 部分資源下載失敗，詳情如下： |
| <code>Failed to download all resources, see details below:</code> | 所有資源都下載失敗，詳情如下： |
| <code>No external resources found in book</code> | 書中找不到外部資源 |
| <code>No errors found</code> | 找不到錯誤 |
| <code>Found one error</code> | 找到 1 個錯誤 |
| <code>Found {} errors</code> | 找到 {} 個錯誤 |
| <code>Fixed one error</code> | 已修正 1 個錯誤 |
| <code>Fixed {} errors</code> | 已修正 {} 個錯誤 |
| <code>One error could not be fixed automatically:</code> | 有 1 個錯誤無法自動修正： |
| <code>{} errors could not be fixed automatically:</code> | 有 {} 個錯誤無法自動修正： |
| <code>Info</code> | 資訊 |
| <code>Some checks are only run once there are no errors, so the book may have more problems than are listed above.</code> | 部分檢查只會在沒有錯誤時執行，因此書中可能還有上述清單未列出的問題。 |
| <code>Fixing HTML</code> | 正在修正 HTML |
| <code>All HTML files fixed<br></code> | 已修正所有 HTML 檔案<br> |
| <code>Removing unused images</code> | 正在移除未使用的圖片 |
| <code>Checking book and fixing errors</code> | 正在檢查書籍並修正錯誤 |
| <code>Downloading external resources</code> | 正在下載外部資源 |
| <code>Failed to download resources with error:</code> | 資源下載失敗，錯誤如下： |
| <code>Beautifying all files</code> | 正在美化所有檔案 |
| <code>All files beautified<br></code> | 已美化所有檔案<br> |
| <code>Path to an OPF file. The metadata in the book is replaced by the metadata from the OPF file, so fields not present in the OPF file, such as the publisher, tags or comments, are cleared. If the book has a metadata jacket, it is regenerated from the new metadata, replacing any changes made to it by hand.</code> | OPF 檔案的路徑。書籍的中繼資料會以 OPF 檔案中的中繼資料取代，因此 OPF 檔案中沒有的欄位（例如出版社、標籤或評論）會清空。如果書中有書籍簡介頁，會依新中繼資料重新產生該頁，覆蓋您手動做的修改。 |

## `ebooks/oeb/polish/tts.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Only the EPUB format has support for embedding speech overlay audio</code> | 只有 EPUB 格式支援嵌入與文字同步的朗讀音訊 |
| <code>Updating book internals</code> | 正在更新書籍內部結構 |
| <code>Sentence: {0} of {1}</code> | 句子：第 {0} 句，共 {1} 句 |

## `ebooks/pdf/html_writer.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Parsed all content for markup transformation</code> | 已剖析所有內容，準備轉換標記 |
| <code>Completed markup transformation</code> | 已完成標記轉換 |

## `ebooks/txt/txtml.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>[Image: {}]</code> | [圖片：{}] |

## `gui2/viewer/llm.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Define</code> | 解釋詞義 |
| <code>Key points</code> | 摘要重點 |
| <code>Fix grammar</code> | 修正文法 |
| <code>Translate</code> | 翻譯 |

## `gui2/viewer/printing.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Inches</code> | 英吋 |
| <code>Centimeters</code> | 公分 |
| <code>Millimeters</code> | 公釐 |
| <code>Points</code> | 點 |
| <code>cm</code> | 公分 |
| <code>mm</code> | 公釐 |

## `gui2/viewer/toolbars.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>{name} ({width}x{height})</code> | {name}（{width} × {height}） |

## `gui2/viewer/ui.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>bookmark</code> | 書籤 |

## `gui_launch.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Required component missing</code> | 缺少必要元件 |
| <code>This computer is missing the Windows MediaPack, which is needed for calibre. Instructions for installing it are &lt;a href="{0}"&gt;available here&lt;/a&gt;.</code> | 這台電腦缺少 calibre 所需的 Windows 媒體功能套件。請參閱&lt;a href="{0}"&gt;安裝說明&lt;/a&gt;。 |

## `library/catalogs/bibtex.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>BIBTEX catalog generator</code> | BIBTEX 書目產生器 |

## `library/catalogs/csv_xml.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>CSV/XML catalog generator</code> | CSV/XML 書目產生器 |
| <code>The fields to output when cataloging books in the database.  Should be a comma-separated list of fields.<br>Available fields: %(fields)s,<br>plus user-created custom fields.<br>Example: %(opt)s=title,authors,tags<br>For XML output, title_sort, author_sort and series_index are output as the sort attribute of the title element, the sort attribute of the authors element and the index attribute of the series element, so select title, authors and series to include them.<br>Default: '%%default'<br>Applies to: CSV, XML output formats</code> | 為資料庫中的書籍建立書目時要輸出的欄位。請以逗號分隔欄位。<br>可用欄位為 %(fields)s，<br>以及使用者建立的自訂欄位。<br>範例：%(opt)s=title,authors,tags<br>輸出 XML 時，title_sort、author_sort 和 series_index 會分別輸出為 title 元素的 sort 屬性、authors 元素的 sort 屬性和 series 元素的 index 屬性。選取 title、authors 和 series 即可納入這些屬性。<br>預設值：'%%default'<br>適用的輸出格式：CSV、XML |

## `library/catalogs/epub_mobi.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>If none of the section switches are specified, all sections are included. To include only some sections, specify the switches for the sections you want.</code> | 若未指定任何章節選項，會納入所有章節。若只要部分章節，請指定所需章節的選項。 |
| <code>AZW3/EPUB/MOBI catalog generator</code> | AZW3/EPUB/MOBI 書目產生器 |
| <code>Save the output from different stages of the conversion pipeline to the specified folder. Useful if you are unsure at which stage of the conversion process a bug is occurring.<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 將轉換流程各階段的輸出儲存至指定資料夾。若不確定轉換過程在哪個階段出錯，可使用此選項。<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Specifies the rules used to exclude books from the generated catalog.<br>The model for an exclusion rule is either<br>('&lt;rule name&gt;','Tags','&lt;comma-separated list of tags&gt;') or<br>('&lt;rule name&gt;','&lt;custom column&gt;','&lt;pattern&gt;').<br>For example:<br>(('Archived books','#status','^Archived$'),)<br>will exclude a book with a value of 'Archived' in the custom column 'status'.<br>For custom columns, the pattern is a case-insensitive regular expression that can match<br>part of the value, so the pattern 'Archived' would also match 'Not archived'.<br>When multiple rules are defined, all rules will be applied.<br>Default: <br>"%default"<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 指定產生書目時用於排除書籍的規則。<br>排除規則可使用下列任一格式<br>('&lt;rule name&gt;','Tags','&lt;comma-separated list of tags&gt;') 或<br>('&lt;rule name&gt;','&lt;custom column&gt;','&lt;pattern&gt;')。<br>例如<br>(('Archived books','#status','^Archived$'),)<br>會排除自訂欄位 'status' 的值為 'Archived' 的書籍。<br>自訂欄位的比對模式為不區分大小寫的正規表示式，只須符合欄位值的一部分，<br>因此 'Archived' 也會符合 'Not archived'。<br>若定義多條規則，會套用所有規則。<br>預設值：<br>"%default"<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Include 'Authors' section in catalog.<br>{0}<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 在書目中加入「作者」章節。<br>{0}<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Include 'Descriptions' section in catalog.<br>{0}<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 在書目中加入「書籍簡介」章節。<br>{0}<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Include 'Genres' section in catalog.<br>{0}<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 在書目中加入「類別」章節。<br>{0}<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Include 'Titles' section in catalog.<br>{0}<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 在書目中加入「書名」章節。<br>{0}<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Include 'Series' section in catalog.<br>{0}<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 在書目中加入「系列」章節。<br>{0}<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Include 'Recently Added' section in catalog.<br>{0}<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 在書目中加入「最近加入」章節。<br>{0}<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Reuse the cover of a matching catalog in the library. Generate a new cover if no existing cover is found.<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 沿用書庫中相符書目的封面。若找不到既有封面，就產生新封面。<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Size hint (in inches) for book covers in catalog.<br>Range: {0} - {1}<br>Default: '%default'<br>Applies to: AZW3, EPUB, MOBI output formats</code> | 書目中書籍封面的建議大小（以英吋為單位）。<br>範圍：{0} - {1}<br>預設值：'%default'<br>適用的輸出格式：AZW3、EPUB、MOBI |
| <code>Error: Preset "{}" not found.</code> | 錯誤：找不到預設組合「{}」。 |
| <code>Stored presets: {}</code> | 已儲存的預設組合：{} |

## `library/catalogs/epub_mobi_builder.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Check 'Excluded genres' regex in the E-book options.<br></code> | 請檢查電子書選項中「排除的類別」的正規表示式。<br> |
| <code>&lt;p&gt;Inconsistent author sort values for author&lt;br/&gt;'{0}':&lt;/p&gt;&lt;p&gt;&lt;center&gt;&lt;b&gt;{1}&lt;/b&gt; != &lt;b&gt;{2}&lt;/b&gt;&lt;/center&gt;&lt;/p&gt;&lt;p&gt;Unable to build MOBI catalog.&lt;br/&gt;Select all books by '{0}', apply correct Author Sort value in Edit Metadata dialog, then rebuild the catalog.&lt;p&gt;</code> | &lt;p&gt;下列作者的排序值不一致&lt;br/&gt;「{0}」：&lt;/p&gt;&lt;p&gt;&lt;center&gt;&lt;b&gt;{1}&lt;/b&gt; != &lt;b&gt;{2}&lt;/b&gt;&lt;/center&gt;&lt;/p&gt;&lt;p&gt;無法建立 MOBI 書目。&lt;br/&gt;請選取「{0}」的所有書籍，在「編輯中繼資料」對話框套用正確的作者排序值，然後重新建立書目。&lt;p&gt; |
| <code>No books to catalog.<br>Check 'Excluded books' rules in the E-book options.<br></code> | 沒有可建立書目的書籍。<br>請檢查電子書選項中「排除的書籍」規則。<br> |
| <code>Catalog template error:</code> | 書目範本錯誤： |
| <code>NCX for descriptions</code> | 書籍簡介的 NCX |

## `library/check_library.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Malformed formats</code> | 格式資料有誤 |
| <code>Malformed book paths</code> | 書籍路徑格式有誤 |

## `library/save_to_disk.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The calibre internal page count</code> | calibre 內部記錄的頁數 |

## `linux.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>It can edit books in both the EPUB and AZW3 (Kindle) formats. It includes various useful tools for checking the book for errors, editing the Table of Contents, performing automated cleanups, etc.</code> | 可編輯 EPUB 和 AZW3（Kindle）格式的書籍，並提供檢查書籍錯誤、編輯目錄、自動清理等實用工具。 |
| <code>On macOS, the command line tools are inside the calibre bundle, for example, if you installed calibre in :file:`/Applications` the command line tools are in :file:`/Applications/calibre.app/Contents/MacOS/`. So, for example, to run :file:`ebook-convert` you would use: :file:`/Applications/calibre.app/Contents/MacOS/ebook-convert`.</code> | 在 macOS 上，命令列工具位於 calibre 應用程式套件內。例如，若將 calibre 安裝在 :file:`/Applications`，命令列工具就位於 :file:`/Applications/calibre.app/Contents/MacOS/`。因此，若要執行 :file:`ebook-convert`，請使用 :file:`/Applications/calibre.app/Contents/MacOS/ebook-convert`。 |

## `srv/ajax.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>templates are not allowed in search expressions</code> | 搜尋運算式中不允許使用範本 |

## `srv/loop.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>An SSL certificate file is set but no SSL private key file is set (the ssl_keyfile option). Either set the private key file as well or remove the certificate file, to use HTTPS both must be set.</code> | 已設定 SSL 憑證檔，但尚未設定 SSL 私鑰檔（ssl_keyfile 選項）。請一併設定私鑰檔，或移除憑證檔設定。使用 HTTPS 必須同時設定這兩個檔案。 |
| <code>An SSL private key file is set but no SSL certificate file is set (the ssl_certfile option). Either set the certificate file as well or remove the private key file, to use HTTPS both must be set.</code> | 已設定 SSL 私鑰檔，但尚未設定 SSL 憑證檔（ssl_certfile 選項）。請一併設定憑證檔，或移除私鑰檔設定。使用 HTTPS 必須同時設定這兩個檔案。 |
| <code>Failed to load the SSL certificate file: {0} and private key file: {1}. Make sure both files exist, are in PEM format and that the private key matches the certificate. Error: {2}</code> | 無法載入 SSL 憑證檔 {0} 和私鑰檔 {1}。請確認兩個檔案都存在、皆為 PEM 格式，且私鑰與憑證相符。錯誤訊息為 {2} |

## `srv/manage_users_cli.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>username [password]</code> | 使用者名稱 [密碼] |
| <code>Give this user only read access</code> | 僅授予此使用者讀取權限 |
| <code>username is required</code> | 必須提供使用者名稱 |
| <code>username</code> | 使用者名稱 |
| <code>username set&#124;reset&#124;toggle&#124;show</code> | 使用者名稱 set&#124;reset&#124;toggle&#124;show |
| <code>username and operation are required</code> | 必須提供使用者名稱和操作 |
| <code>[options] username [library_name ...]</code> | [選項] 使用者名稱 [書庫名稱 ...] |
| <code>Specify the action to perform.<br>A value of "show" shows the current library restrictions for the specified user.<br>A value of "allow-all" removes all library restrictions.<br>A value of "allow" allows access to only the specified libraries.<br>A value of "block" allows access to all, except the specified libraries.<br>A value of "per-library" sets per library restrictions. In this case the libraries list is interpreted as a list of library name followed by restriction to apply, followed by next library name and so on. Using a restriction of "=" removes any previous restriction on that library.</code> | 指定要執行的操作。<br>「show」顯示指定使用者目前的書庫存取限制。<br>「allow-all」移除所有書庫存取限制。<br>「allow」只允許存取指定的書庫。<br>「block」允許存取指定書庫以外的所有書庫。<br>「per-library」分別設定各書庫的存取限制。此時請在書庫清單依序列出書庫名稱、要套用的限制、下一個書庫名稱及其限制，依此類推。將限制設為「=」即可移除該書庫先前設定的限制。 |
| <code>Unknown command: {}</code> | 未知的命令：{} |
| <code>Manage the user accounts for calibre-server. Available commands are:</code> | 管理 calibre-server 的使用者帳號。可用的命令如下。 |
| <code>Use {} for help on individual commands</code> | 使用 {} 查看各命令的說明 |
| <code>Prevent {} from changing their own password via the web</code> | 禁止 {} 透過網頁變更自己的密碼 |
| <code>Allow {} to change their own password via the web</code> | 允許 {} 透過網頁變更自己的密碼 |
| <code>Change if {} is allowed to set their own password</code> | 變更是否允許 {} 自行設定密碼 |

## `srv/opds.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>First</code> | 第一頁 |
| <code>Search book contents</code> | 搜尋書籍內容 |

## `srv/standalone.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Manage the database of users allowed to connect to this server. You can use it in automated mode by adding a --. See {0} for details. See also the {1} option.</code> | 管理允許連線至此伺服器的使用者資料庫。加上 -- 即可使用自動化模式。詳見 {0}，另請參閱 {1} 選項。 |
| <code>There is no calibre library at: %s</code> | 下列位置沒有 calibre 書庫：%s |
| <code>Cannot use more than one library with CALIBRE_OVERRIDE_DATABASE_PATH</code> | 設定 CALIBRE_OVERRIDE_DATABASE_PATH 時只能使用一個書庫 |
| <code>No database found at CALIBRE_OVERRIDE_DATABASE_PATH: {}</code> | 在 CALIBRE_OVERRIDE_DATABASE_PATH 指定的位置找不到資料庫：{} |

## `srv/users.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The password must not contain control characters, line breaks or invisible formatting characters</code> | 密碼不得包含控制字元、換行符號或隱藏的格式字元 |

## `utils/exim.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Failed to install the restored settings with error: {0}. Could not restore the previous settings, they are preserved at: {1}</code> | 安裝還原的設定時發生錯誤 {0}。無法復原先前的設定，已將它們保留在 {1} |
| <code>Verification failed: {}</code> | 驗證失敗，原因為 {} |
| <code>Verification failed with {} errors</code> | 驗證失敗，共有 {} 個錯誤 |
| <code>Verified all {} exported files</code> | 已驗證匯出的全部 {} 個檔案 |

## `utils/ffml_processor.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Template documentation markup error</code> | 範本說明文件的標記有誤 |
| <code>Showing the documentation in English because of the {} error:</code> | 因發生 {} 錯誤，改以英文顯示說明文件： |
| <code>Documentation containing the error:</code> | 說明文件包含錯誤： |

## `utils/formatter.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>{0}: {1} near {2} on line {3}</code> | {0}：{1}，位於第 {3} 行的 {2} 附近 |
| <code>{0}: {1} near {2}</code> | {0}：{1}，位於 {2} 附近 |
| <code>'End of program'</code> | 「程式結尾」 |
| <code>Failed to scan program. Invalid input '{0}'</code> | 無法掃描程式，輸入的「{0}」無效 |
| <code>Expected end of program, found '{0}'</code> | 預期程式結束，卻找到「{0}」 |
| <code>{0} statement: expected '{1}', found '{2}'</code> | {0} 陳述式應為「{1}」，卻找到「{2}」 |
| <code>'{0}' statement: expected an identifier</code> | 「{0}」陳述式應使用識別字 |
| <code>{0} statement: expected '(', found '{1}'</code> | {0} 陳述式應為「(」，卻找到「{1}」 |
| <code>{0} statement: expected ')', found '{1}'</code> | {0} 陳述式應為「)」，卻找到「{1}」 |
| <code>'{0}' statement: expected a function name identifier</code> | 「{0}」陳述式應使用函式名稱識別字 |
| <code>Function name '{0}' is already defined</code> | 已定義函式名稱「{0}」 |
| <code>'{0}' statement: expected a '('</code> | 「{0}」陳述式應有「(」 |
| <code>Parameters to a function must be variables or assignments</code> | 函式參數必須是變數或指派式 |
| <code>'{0}' statement: expected a ')' at end of argument list</code> | 「{0}」陳述式的參數清單結尾應有「)」 |
| <code>'{0}' statement: missing ':'</code> | 「{0}」陳述式缺少「:」 |
| <code>'{0}' statement: missing the closing '{1}'</code> | 「{0}」陳述式結尾缺少「{1}」 |
| <code>A stored template must begin with '{0}' or {1}</code> | 已儲存的範本必須以「{0}」或「{1}」開頭 |
| <code>Expected '{0}', found '{1}'</code> | 預期為「{0}」，卻找到「{1}」 |
| <code>Expected a '{0}' for function call, found '{1}'</code> | 呼叫函式時應有「{0}」，卻找到「{1}」 |
| <code>Parameters to '{0}' must be variables or assignments</code> | 「{0}」的參數必須是變數或指派式 |
| <code>Incorrect number of arguments for function {0}</code> | 函式 {0} 的參數數量不正確 |
| <code>Expected an expression, found '{0}'</code> | 預期為運算式，卻找到「{0}」 |
| <code>{0} outside of for loop</code> | {0} 位於 for 迴圈之外 |
| <code>Keyword arguments are not allowed</code> | 不允許使用關鍵字參數 |
| <code>Don't call {0}. Instead use {1}</code> | 請勿命名為 {0}，請改用 {1} |
| <code>Invalid character name '{0}'</code> | 字元名稱「{0}」無效 |
| <code>Incorrect number of arguments</code> | 參數數量不正確 |
| <code>Error in function {0} :: {1}</code> | 函式 {0} 發生錯誤，原因為 {1} |
| <code>No function named {!r} exists</code> | 找不到名為 {!r} 的函式 |
| <code>Interpreter: {0} - line number {1}</code> | 直譯器在第 {1} 行發生錯誤 {0} |
| <code>Unhandled exception '{0}'</code> | 未處理的例外狀況「{0}」 |
| <code>{0}: {1} must be an integer</code> | {0}：{1} 必須是整數 |
| <code>{0}: the range length ({1}) is larger than the limit ({2})</code> | {0}：範圍長度（{1}）超過上限（{2}） |
| <code>Unknown identifier '{0}'</code> | 未知的識別字「{0}」 |
| <code>before evaluating arguments</code> | 計算參數前 |
| <code>after evaluating arguments</code> | 計算參數後 |
| <code> returned value</code> |  傳回值 |
| <code>Function {0}: argument count mismatch -- {1} given, at most {2} required</code> | 函式 {0} 的參數數量不符，已提供 {1} 個，最多可接受 {2} 個 |
| <code>Unknown field '{0}'</code> | 未知的欄位「{0}」 |
| <code>Field '{0}' is either not a field or not a list</code> | 「{0}」不是有效的清單欄位 |
| <code>Error during string comparison: operator '{0}'</code> | 比較字串時發生錯誤，使用的運算子為「{0}」 |
| <code>Value used in comparison is not a number: operator '{0}'</code> | 比較的值不是數字，使用的運算子為「{0}」 |
| <code>Error during operator evaluation: operator '{0}'</code> | 計算運算子「{0}」時發生錯誤 |
| <code>Function {0}: invalid character name '{1}</code> | 函式 {0} 的字元名稱「{1}」無效 |
| <code>Internal error evaluating an expression: '{0}'</code> | 計算運算式時發生內部錯誤「{0}」 |
| <code>Error in function {0} on line {1} : {2} - {3}</code> | 函式 {0} 第 {1} 行發生錯誤，{2} - {3} |
| <code>The Python template returned a non-string value: {!r}</code> | Python 範本傳回的值不是字串，值為 {!r} |
| <code>Python templates disallowed by the {} environment variable</code> | 因環境變數 {} 的限制，已停用 Python 範本 |
| <code>Python templates disallowed by policy for this formatter</code> | 基於安全原則，目前的格式化程式已停用 Python 範本 |
| <code>Syntax error on line {0} column {1}: text {2}</code> | 第 {0} 行第 {1} 欄有語法錯誤，文字為 {2} |
| <code>The {0} function is not defined in the template</code> | 範本中未定義 {0} 函式 |
| <code>Formatter state restored before saved</code> | 格式化程式尚未儲存狀態就嘗試還原 |
| <code>No such variable {0}</code> | 變數 {0} 不存在 |

## `utils/formatter_functions.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Relational</code> | 關係比較 |
| <code>String manipulation</code> | 字串操作 |
| <code>If-then-else</code> | 條件判斷 |
| <code>Arithmetic</code> | 算術運算 |
| <code>Recursion</code> | 遞迴 |
| <code>List manipulation</code> | 清單操作 |
| <code>List lookup</code> | 清單查詢 |
| <code>Get values from metadata</code> | 從中繼資料取得值 |
| <code>Iterate over values</code> | 逐一處理各值 |
| <code>Boolean</code> | 布林值 |
| <code>Formatting values</code> | 格式化數值 |
| <code>Case changes</code> | 大小寫轉換 |
| <code>Date functions</code> | 日期函式 |
| <code>Database functions</code> | 資料庫函式 |
| <code>URL functions</code> | 網址函式 |
| <code>GUI functions</code> | 圖形介面函式 |
| <code>The function {} can be used only in the GUI</code> | 函式 {} 只能在圖形介面中使用 |
| <code>In function {}: The database has been closed</code> | 函式 {} 使用的資料庫已關閉 |
| <code>Aliases: {}</code> | 別名：{} |
| <code>lookup() requires a value followed by zero or more pattern and key pairs and then a fallback key. The three argument form lookup(value, if_not_empty_key, if_empty_key) is also supported.</code> | lookup() 需要一個值，接著可指定零組或多組配對的比對模式與索引鍵，最後指定備用索引鍵。也支援三個參數的寫法 lookup(value, if_not_empty_key, if_empty_key)。 |
| <code>switch requires an even number of arguments</code> | switch 需要偶數個參數 |
| <code>switch_if requires an odd number of arguments</code> | switch_if 需要奇數個參數 |
| <code>{} requires 2 or 4 arguments</code> | {} 需要 2 或 4 個參數 |
| <code>No book formats found so the path can't be generated</code> | 找不到書籍格式，無法產生路徑 |
| <code>subitems: the separator must not be empty</code> | subitems 的分隔符號不得為空 |
| <code>Function {0}: Unknown field '{1}'</code> | 函式 {0} 使用了未知的欄位「{1}」 |
| <code>Function {0}: field '{1}' is not a date</code> | 函式 {0} 的欄位「{1}」不是日期 |
| <code>Invalid 'List, separator' pairs. Every list must have one associated separator</code> | 「清單、分隔符號」配對無效。每個清單都必須有對應的分隔符號 |
| <code>{0}: length ({1}) longer than limit ({2})</code> | {0}：長度（{1}）超過上限（{2}） |
| <code>{0}: invalid calculation specifier '{1}'</code> | {0}：計算規格「{1}」無效 |
| <code>{0}: error: {1}</code> | {0} 發生錯誤 {1} |
| <code>connected_device_name: invalid storage location "{}"</code> | connected_device_name 的儲存位置「{}」無效 |
| <code>The book_count() function cannot be used in a composite column</code> | 複合欄位不能使用 book_count() 函式 |
| <code>The book_values() function cannot be used in a composite column</code> | 複合欄位不能使用 book_values() 函式 |
| <code>The column {} doesn't exist</code> | 欄位 {} 不存在 |
| <code>{0}() requires a separator and accepts one optional pattern</code> | {0}() 需要一個分隔符號，另可指定一個比對模式 |
| <code>{} requires an odd number of arguments</code> | {} 需要奇數個參數 |
| <code>{} requires at least 3 arguments</code> | {} 至少需要 3 個參數 |
| <code>{} requires at least 5 arguments</code> | {} 至少需要 5 個參數 |
| <code>{} requires at least one group of 3 arguments</code> | {} 至少需要一組三個參數 |
| <code>In {} the third argument of a group must be 0, 1, or 2, not {}</code> | 在 {} 中，每組的第三個參數必須是 0、1 或 2，收到的值為 {} |
| <code>In {} the second argument must be 0, or 1, not {}</code> | 在 {} 中，第二個參數必須是 0 或 1，收到的值為 {} |
| <code>the {0} parameter must be one of {1}</code> | {0} 參數必須是 {1} 其中之一 |
| <code>The {} format specifier is not valid</code> | {} 的格式規格無效 |
| <code>The group {} has too many suffixes</code> | 群組 {} 的後置文字過多 |
| <code>The sort_book_ids function requires at least 3 arguments</code> | sort_book_ids 函式至少需要 3 個參數 |
| <code>The id and direction arguments must be in pairs</code> | id 和 direction 參數必須成對出現 |
| <code>Template output</code> | 範本輸出 |
| <code>This function cannot be called directly. It is built into the formatter</code> | 無法直接呼叫這個函式。它是格式化程式的內建函式。 |

## `utils/grammar/checker.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Possible error, found by the neural network</code> | 神經網路偵測到可能的錯誤 |

## `utils/grammar/models.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Vocabulary</code> | 詞彙 |

## `utils/grammar/worker.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The grammar checking worker process crashed</code> | 文法檢查背景程序異常終止 |
| <code>Failed to start the grammar checking worker process</code> | 無法啟動文法檢查背景程序 |
| <code>Failed to start the grammar suggestions worker process</code> | 無法啟動文法建議背景程序 |

## `utils/localization.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>Serbian (Latin)</code> | 塞爾維亞文（拉丁字母） |

## `utils/smtp.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog [options] [from to text]<br><br>Send mail using the SMTP protocol. %prog has two modes of operation. In the<br>compose mode you specify from to and text and these are used to build and<br>send an email message. In the filter mode, %prog reads a complete email<br>message from STDIN and sends it.<br><br>text is the body of the email message.<br>If text is not specified, a complete email message is read from STDIN.<br>from is the email address of the sender and to is the email address<br>of the recipient. When a complete email is read from STDIN, from and to<br>are optional and are only used in the SMTP negotiation, the message headers<br>are not modified. If they are not specified, the sender is read from the<br>From header and the recipients from the To, Cc and Bcc headers of the message.<br></code> | %prog [options] [from to text]<br><br>透過 SMTP 通訊協定傳送電子郵件。%prog 有兩種操作模式。撰寫模式使用指定的 from、to 和 text 建立並傳送郵件。篩選模式下，%prog 從標準輸入（STDIN）讀取完整郵件後送出。<br><br>text 是郵件本文。若省略 text，便會從標準輸入讀取完整郵件。from 是寄件者的電子郵件地址，to 是收件者的電子郵件地址。從標準輸入讀取完整郵件時，from 和 to 可以省略，且僅用於 SMTP 交涉，不會修改郵件標頭。若未指定，會從郵件的 From 標頭讀取寄件者，並從 To、Cc 和 Bcc 標頭讀取收件者。<br> |
| <code>Timeout for connection, in seconds. Default is to wait indefinitely.</code> | 連線逾時秒數。預設會一直等候。 |

## `web/feeds/recipes/model.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>{language} ({country})</code> | {language}（{country}） |

## `web/fetch/simple.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>%prog URL<br><br>Where URL is for example: {}</code> | %prog URL<br><br>網址範例：{} |
| <code>Base folder into which URL is saved. Default is %default</code> | 儲存網址內容的根資料夾。預設為 %default |
| <code>The maximum number of files to download. This only applies to files from &lt;a href&gt; tags, the starting URL is not counted. Default is %default</code> | 下載檔案數量上限。僅計入透過 &lt;a href&gt; 標記連結的檔案，不含起始網址。預設為 %default |
| <code>Only links that match this regular expression will be followed. This option can be specified multiple times, in which case as long as a link matches any one regexp, it will be followed. By default all links are followed. Relative links are resolved to full URLs before matching, the regexp can match anywhere in the URL and matching is case insensitive. The starting URL is always downloaded.</code> | 只追蹤符合此正規表示式的連結。可多次指定此選項，連結只要符合其中一個運算式就會追蹤。預設追蹤所有連結。相對連結會先轉成完整網址再比對，可比對網址中的任意位置，不區分大小寫。一定會下載起始網址。 |
| <code>Any link that matches this regular expression will be ignored. This option can be specified multiple times, in which case as long as any regexp matches a link, it will be ignored. By default, no links are ignored. If both filter regexp and match regexp are specified, then filter regexp is applied first. Relative links are resolved to full URLs before matching, the regexp can match anywhere in the URL and matching is case insensitive. The starting URL is always downloaded.</code> | 忽略符合此正規表示式的連結。可多次指定此選項，連結只要符合其中一個運算式就會忽略。預設不忽略任何連結。若同時指定排除與符合的正規表示式，會先套用排除條件。相對連結會先轉成完整網址再比對，可比對網址中的任意位置，不區分大小寫。一定會下載起始網址。 |

## `resources/default_tweaks.py`

| 原文 | 中文說明 |
| --- | --- |
| <code>The algorithm used to assign a book added to an existing series a series number.<br>New series numbers assigned using this tweak are always integer values, except<br>if a constant non-integer is specified.<br>Possible values are:<br>next - First available integer larger than the largest existing number<br>first_free - First available integer larger than 0<br>next_free - First available integer larger than the smallest existing number<br>last_free - First available integer smaller than the largest existing number. Return largest existing + 1 if no free number is found<br>const - Assign the number 1 always<br>no_change - Do not change the series index<br>a number - Assign that number always. The number is not in quotes. Note that 0.0 can be used here.<br>Examples:<br>series_index_auto_increment = 'next'<br>series_index_auto_increment = 'next_free'<br>series_index_auto_increment = 16.5<br><br>Set the use_series_auto_increment_tweak_when_importing tweak to True to<br>use the above values when importing/adding books. If this tweak is set to<br>False (the default) then the series number will be set to 1 if it is not<br>explicitly set during the import. If set to True, then the<br>series index will be set according to the series_index_auto_increment setting.<br>Note that the use_series_auto_increment_tweak_when_importing tweak is used<br>only when a value is not provided during import. If the importing regular<br>expression produces a value for series_index, or if you are reading metadata<br>from books and the import plugin produces a value, then that value will<br>be used irrespective of the setting of the tweak.</code> | 設定書籍加入既有系列時，如何指派系列編號。除非指定固定的非整數，否則新編號一律為整數。可用值如下。<br><br>    next：大於目前最大編號的第一個可用整數。<br>    first_free：大於 0 的第一個可用整數。<br>    next_free：大於目前最小編號的第一個可用整數。<br>    last_free：小於目前最大編號的第一個可用整數；若沒有空號，使用目前最大編號加 1。<br>    const：一律指派 1。<br>    no_change：保留原本的系列編號。<br>    數字：一律指派指定數字，不加引號，也可使用 0.0。<br><br>範例：<br>    series_index_auto_increment = 'next'<br>    series_index_auto_increment = 'next_free'<br>    series_index_auto_increment = 16.5<br><br>若要在匯入或加入書籍時套用以上規則，請將 use_series_auto_increment_tweak_when_importing 設為 True。預設為 False，此時匯入過程未明確提供編號的書籍會使用 1；設為 True 則依 series_index_auto_increment 決定。這項設定僅適用於匯入時未提供編號的情況。如果匯入用的正規表示式已產生 series_index，或讀取書籍中繼資料的外掛已提供編號，一律採用該值。 |
| <code>Set this if the completion separator should be appended to the end of the<br>completed text to automatically begin a new completion operation for authors.<br>It can be either True or False</code> | 設定完成作者姓名的自動補齊後，是否在文字末尾加入分隔字元，以自動開始補齊下一位作者。可填 True 或 False。 |
| <code>The algorithm used to copy author to author_sort.<br>Possible values are:<br>invert: use "fn ln" -&gt; "ln, fn"<br>copy  : copy author to author_sort without modification<br>comma : use 'copy' if there is a ',' in the name, otherwise use 'invert'<br>nocomma : "fn ln" -&gt; "ln fn" (without the comma)<br>When this tweak is changed, the author_sort values stored with each author<br>must be recomputed by right-clicking on an author in the left-hand tags<br>panel, selecting 'Manage authors', and pressing<br>'Recalculate all author sort values'.<br><br>The author_name_suffixes are words that are ignored when they occur at the<br>end of an author name. The case of the suffix is ignored and trailing<br>periods are automatically handled.<br><br>The same is true for author_name_prefixes.<br><br>The author_name_copywords are a set of words which, if they occur in an<br>author name, cause the automatically generated author sort string to be<br>identical to the author's name. This means that the sort for a string like<br>"Acme Inc." will be "Acme Inc." instead of "Inc., Acme".<br><br>If author_use_surname_prefixes is enabled, any of the words in<br>author_surname_prefixes will be treated as a prefix to the surname, if they<br>occur before the surname. So for example, "John von Neumann" would be sorted<br>as "von Neumann, John" and not "Neumann, John von".</code> | 設定將作者名稱複製到 author_sort 時使用的演算法。下列 fn 代表名字，ln 代表姓氏。<br><br>    invert：將 "fn ln" 轉為 "ln, fn"。<br>    copy：直接複製作者名稱，不作變更。<br>    comma：名稱中有逗號「,」時使用 copy，否則使用 invert。<br>    nocomma：將 "fn ln" 轉為 "ln fn"，不加逗號。<br><br>變更此設定後，必須重新計算各作者已儲存的排序值。在左側標籤面板的作者上按右鍵，選擇「管理作者」，再按「重新計算所有作者排序值」。<br><br>author_name_suffixes 列出作者姓名末尾可忽略的字詞。比對時不區分大小寫，並會自動處理末尾句點。author_name_prefixes 對姓名開頭的字詞採用相同處理。<br><br>author_name_copywords 列出的字詞只要出現在作者姓名中，就會使自動產生的排序字串與作者名稱完全相同。例如 "Acme Inc." 的排序值會維持 "Acme Inc."，而不會變成 "Inc., Acme"。<br><br>啟用 author_use_surname_prefixes 後，author_surname_prefixes 中的字詞若出現在姓氏前方，會視為姓氏的一部分。例如 "John von Neumann" 會排序為 "von Neumann, John"，而不會變成 "Neumann, John von"。 |
| <code>Use author_sort and/or series_sort for names in Tag browser</code> | 在標籤瀏覽器使用作者或系列的排序欄位名稱 |
| <code>Set which author or series field is used to display as the item name in the<br>Tag browser (the list of authors, series, publishers etc on the left hand<br>side). The choices for author are 'author' and 'author_sort'. The choices for<br>series are 'series' and 'series_sort'. This tweak affects only what is<br>displayed under the category in the Tag browser and Content server. Please<br>note that if you set this to …_sort, it is possible to see duplicate names in<br>the list because although it is guaranteed that author and series names are<br>unique, there is no such guarantee for their sort values. Showing duplicates<br>won't break anything but it could lead to some confusion. The tooltip for an<br>item will show the item's name no matter how you set this tweak.<br>Examples:<br>categories_use_field_for_author_name = 'author'<br>categories_use_field_for_author_name = 'author_sort'<br>categories_use_field_for_series_name = 'series'<br>categories_use_field_for_series_name = 'series_sort'</code> | 設定標籤瀏覽器與內容伺服器顯示作者、系列名稱時使用的欄位。作者可選 'author' 或 'author_sort'，系列可選 'series' 或 'series_sort'。排序欄位的值可能重複，因此清單可能顯示同名項目。工具提示仍會顯示原本名稱。 |
| <code>Sort and group authors by name in the Tag browser</code> | 依作者姓名排序及分組 |
| <code>By default, authors (and custom columns containing names) in the Tag browser<br>and Content server are sorted, and grouped when partitioning by first<br>letter, using the author sort value, typically the last name. Set this to<br>True to use the author name instead, so that, for example, "John Smith" is<br>sorted and grouped under "J" rather than "S". This also affects the values<br>available as first.sort and last.sort in categories_collapsed_name_template.<br>This tweak is ignored if categories_use_field_for_author_name is set to<br>'author_sort'.<br>Examples:<br>categories_sort_authors_by_name = False<br>categories_sort_authors_by_name = True</code> | 標籤瀏覽器與內容伺服器預設依作者排序值（通常是姓氏）排列作者及包含人名的自訂欄位，按首字母分組時也使用此值。設為 True 可改用顯示姓名。例如 John Smith 會歸在 J 而非 S。<br><br>此設定也會影響 categories_collapsed_name_template 中的 first.sort 和 last.sort。若 categories_use_field_for_author_name 設為 'author_sort'，此設定不生效。<br><br>    categories_sort_authors_by_name = False<br>    categories_sort_authors_by_name = True |
| <code>Format to be used for publication date and the timestamp (date).<br>A string controlling how the publication date is displayed in the GUI<br>d     the day as number without a leading zero (1 to 31)<br>dd    the day as number with a leading zero (01 to 31)<br>ddd   the abbreviated localized day name (e.g. 'Mon' to 'Sun')<br>dddd  the long localized day name (e.g. 'Monday' to 'Sunday')<br>M     the month as number without a leading zero (1-12)<br>MM    the month as number with a leading zero (01-12)<br>MMM   the abbreviated localized month name (e.g. 'Jan' to 'Dec')<br>MMMM  the long localized month name (e.g. 'January' to 'December')<br>yy    the year as two digit number (00-99)<br>yyyy  the year as four digit number<br>h     the hours without a leading 0 (1 to 12 with am/pm or 0 to 23 without am/pm)<br>hh    the hours with a leading 0 (01 to 12 with am/pm or 00 to 23 without am/pm)<br>m     the minutes without a leading 0 (0 to 59)<br>mm    the minutes with a leading 0 (00 to 59)<br>s     the seconds without a leading 0 (0 to 59)<br>ss    the seconds with a leading 0 (00 to 59)<br>ap    use a 12-hour clock instead of a 24-hour clock, with "ap" replaced by the lowercase localized string for am or pm<br>AP    use a 12-hour clock instead of a 24-hour clock, with "AP" replaced by the uppercase localized string for AM or PM<br>aP    use a 12-hour clock instead of a 24-hour clock, with "aP" replaced by the localized string for am or pm<br>Ap    use a 12-hour clock instead of a 24-hour clock, with "Ap" replaced by the localized string for AM or PM<br>iso   the date with time and timezone. Must be the only format present<br>For example, given the date of 9 Jan 2010, the following formats show<br>MMM yyyy ==&gt; Jan 2010    yyyy ==&gt; 2010       dd MMM yyyy ==&gt; 09 Jan 2010<br>MM/yyyy ==&gt; 01/2010      d/M/yy ==&gt; 9/1/10   yy ==&gt; 10<br><br>publication default if not set: MMM yyyy<br>timestamp default if not set: dd MMM yyyy<br>last_modified_display_format if not set: dd MMM yyyy</code> | 設定介面中出版日期與時間戳記（日期）的顯示格式。<br><br>    d：日期，不補零（1 到 31）。<br>    dd：日期，補零（01 到 31）。<br>    ddd：依語系顯示星期縮寫，例如 Mon 到 Sun。<br>    dddd：依語系顯示完整星期名稱，例如 Monday 到 Sunday。<br>    M：月份，不補零（1 到 12）。<br>    MM：月份，補零（01 到 12）。<br>    MMM：依語系顯示月份縮寫，例如 Jan 到 Dec。<br>    MMMM：依語系顯示完整月份名稱，例如 January 到 December。<br>    yy：兩位數年份（00 到 99）。<br>    yyyy：四位數年份。<br>    h：小時，不補零；依 am/pm 設定使用 0 到 11 或 0 到 23。<br>    hh：小時，補零；依 am/pm 設定使用 00 到 11 或 00 到 23。<br>    m：分鐘，不補零（0 到 59）。<br>    mm：分鐘，補零（00 到 59）。<br>    s：秒數，不補零（0 到 59）。<br>    ss：秒數，補零（00 到 59）。<br>    ap：使用十二小時制，並以語系對應的小寫 am 或 pm 取代 ap。<br>    AP：使用十二小時制，並以語系對應的大寫 AM 或 PM 取代 AP。<br>    aP：使用十二小時制，並以語系對應的 am 或 pm 字串取代 aP。<br>    Ap：使用十二小時制，並以語系對應的 AM 或 PM 字串取代 Ap。<br>    iso：包含時間與時區的日期；不能與其他格式混用。<br><br>以 2010 年 1 月 9 日為例：<br>    MMM yyyy ==&gt; Jan 2010    yyyy ==&gt; 2010       dd MMM yyyy ==&gt; 09 Jan 2010<br>    MM/yyyy ==&gt; 01/2010      d/M/yy ==&gt; 9/1/10   yy ==&gt; 10<br><br>未設定時，出版日期使用 MMM yyyy，時間戳記使用 dd MMM yyyy，last_modified_display_format 使用 dd MMM yyyy。 |
| <code>Control title and series sorting in the library view. If set to<br>'library_order', the title sort field will be used instead of the title.<br>Unless you have manually edited the title sort field, leading articles such as<br>The and A will be ignored. If set to 'strictly_alphabetic', the titles will be<br>sorted as-is (sort by title instead of title sort). For example, with<br>library_order, The Client will sort under 'C'. With strictly_alphabetic, the<br>book will sort under 'T'.<br>This flag affects calibre's library display. It has no effect on devices. In<br>addition, titles for books added before changing the flag will retain their<br>order until the title is edited. Editing a title and hitting Enter<br>without changing anything is sufficient to change the sort. Or you can use<br>the 'Update title sort' action in the Bulk metadata edit dialog to update<br>it for many books at once.</code> | 控制書庫檢視中書名與系列的排序方式。設為 'library_order' 時，使用書名排序欄位；除非您手動編輯過該欄位，否則會忽略開頭的 The、A 等冠詞。設為 'strictly_alphabetic' 時，直接依原本書名排序。例如 The Client 在 library_order 下排在 C，在 strictly_alphabetic 下排在 T。<br><br>此設定影響 calibre 書庫的顯示，不影響裝置。變更前已加入的書籍會保留原有排序，直到再次編輯書名。只要進入書名編輯後按 Enter，即使不修改文字，也足以更新排序；也可在批次編輯中繼資料視窗使用「更新書名排序」一次更新多本書。 |
| <code>Specify renaming rules for SONY collections. This tweak is only applicable if<br>metadata management is set to automatic. Collections on SONYs are named<br>depending upon whether the field is standard or custom. A collection derived<br>from a standard field is named for the value in that field.<br><br>For example, if the standard 'series' column contains the value 'Darkover', then the<br>collection name is 'Darkover'. A collection derived from a custom field will<br>have the name of the field added to the value. For example, if a custom series<br>column named 'My Series' contains the name 'Darkover', then the collection<br>will by default be named 'Darkover (My Series)'. For purposes of this<br>documentation, 'Darkover' is called the value and 'My Series' is called the<br>category. If two books have fields that generate the same collection name,<br>then both books will be in that collection.<br><br>This set of tweaks lets you specify for a standard or custom field how<br>the collections are to be named. You can use it to add a description to a<br>standard field, for example 'Foo (Tag)' instead of the 'Foo'. You can also use<br>it to force multiple fields to end up in the same collection.<br><br>For example, you could force the values in 'series', '#my_series_1', and<br>'#my_series_2' to appear in collections named 'some_value (Series)', thereby<br>merging all of the fields into one set of collections.<br><br>There are two related tweaks. The first determines the category name to use<br>for a metadata field.  The second is a template, used to determines how the<br>value and category are combined to create the collection name.<br>The syntax of the first tweak, sony_collection_renaming_rules, is:<br>{'field_lookup_name':'category_name_to_use', 'lookup_name':'name', ...}<br><br>The second tweak, sony_collection_name_template, is a template. It uses the<br>same template language as plugboards and save templates. This tweak controls<br>how the value and category are combined together to make the collection name.<br>The only two fields available are {category} and {value}. The {value} field is<br>never empty. The {category} field can be empty. The default is to put the<br>value first, then the category enclosed in parentheses, it isn't empty:<br>'{value} {category:&#124;(&#124;)}'<br><br>Examples: The first three examples assume that the second tweak<br>has not been changed.<br><br>1) I want three series columns to be merged into one set of collections. The<br>column lookup names are 'series', '#series_1' and '#series_2'. I want nothing<br>in the parenthesis. The value to use in the tweak value would be:<br>sony_collection_renaming_rules={'series':'', '#series_1':'', '#series_2':''}<br><br>2) I want the word '(Series)' to appear on collections made from series, and<br>the word '(Tag)' to appear on collections made from tags. Use:<br>sony_collection_renaming_rules={'series':'Series', 'tags':'Tag'}<br><br>3) I want 'series' and '#myseries' to be merged, and for the collection name<br>to have '(Series)' appended. The renaming rule is:<br>sony_collection_renaming_rules={'series':'Series', '#myseries':'Series'}<br><br>4) Same as example 2, but instead of having the category name in parentheses<br>and appended to the value, I want it prepended and separated by a colon, such<br>as in Series: Darkover. I must change the template used to format the category name<br><br>The resulting two tweaks are:<br>sony_collection_renaming_rules={'series':'Series', 'tags':'Tag'}<br>sony_collection_name_template='{category:&#124;&#124;: }{value}'</code> | 指定 SONY 藏書的重新命名規則，僅在中繼資料管理設為自動時適用。標準欄位產生的藏書直接使用欄位值作為名稱，例如 series 欄位值為 Darkover 時，藏書名稱就是 Darkover。自訂欄位產生的藏書則會附加欄位名稱，例如自訂系列欄位 My Series 的值為 Darkover 時，預設名稱為 Darkover (My Series)。以下將 Darkover 稱為「值」，My Series 稱為「分類」。兩本書若產生相同的藏書名稱，就會放入同一個藏書。<br><br>可為標準或自訂欄位指定命名方式，例如把 Foo 改為 Foo (Tag)，或將多個欄位合併為同一組藏書。例如 series、#my_series_1、#my_series_2 的值都可產生 some_value (Series) 形式的名稱。<br><br>兩項設定共同控制命名。sony_collection_renaming_rules 指定各中繼資料欄位使用的分類名稱，語法如下：<br>    {'field_lookup_name':'category_name_to_use', 'lookup_name':'name', ...}<br><br>sony_collection_name_template 使用與中繼資料轉換規則及儲存範本相同的範本語言，將值與分類組合成藏書名稱。僅可使用 {category} 與 {value}；{value} 不會空白，{category} 可以空白。預設先放值，再將非空白分類放入括號：<br>    '{value} {category:&#124;(&#124;)}'<br><br>下列前三個範例都假設未變更 sony_collection_name_template。<br><br>1）將 series、#series_1、#series_2 合併為同一組藏書，不附加括號：<br>    sony_collection_renaming_rules={'series':'', '#series_1':'', '#series_2':''}<br><br>2）系列產生的藏書附加 (Series)，標籤產生的藏書附加 (Tag)：<br>    sony_collection_renaming_rules={'series':'Series', 'tags':'Tag'}<br><br>3）將 series 與 #myseries 合併，並在名稱末尾附加 (Series)：<br>    sony_collection_renaming_rules={'series':'Series', '#myseries':'Series'}<br><br>4）與範例 2 相同，但將分類放在值前方並以冒號分隔，例如 Series: Darkover。需同時變更兩項設定：<br>    sony_collection_renaming_rules={'series':'Series', 'tags':'Tag'}<br>    sony_collection_name_template='{category:&#124;&#124;: }{value}' |
| <code>Specify how SONY collections are sorted. This tweak is only applicable if<br>metadata management is set to automatic. You can indicate which metadata is to<br>be used to sort on a collection-by-collection basis. The format of the tweak<br>is a list of metadata fields from which collections are made, followed by the<br>name of the metadata field containing the sort value.<br>Example: The following indicates that collections built from pubdate and tags<br>are to be sorted by the value in the custom column '#mydate', that collections<br>built from 'series' are to be sorted by 'series_index', and that all other<br>collections are to be sorted by title. If a collection metadata field is not<br>named, then if it is a series- based collection it is sorted by series order,<br>otherwise it is sorted by title order.<br>[(['pubdate', 'tags'],'#mydate'), (['series'],'series_index'), (['*'], 'title')]<br>Note that the bracketing and parentheses are required. The syntax is<br>[ ( [list of fields], sort field ) , ( [ list of fields ] , sort field ) ]<br>Default: empty (no rules), so no collection attributes are named.</code> | 指定 SONY 藏書的排序方式，僅在中繼資料管理設為自動時適用。可針對各個藏書指定排序用的中繼資料欄位。設定值為一份清單，每個項目包含產生藏書的欄位清單，以及提供排序值的欄位名稱。<br><br>例如下列設定表示：由 pubdate 或 tags 產生的藏書依自訂欄位 #mydate 排序；由 series 產生的藏書依 series_index 排序；其餘藏書依 title 排序。<br>    [(['pubdate', 'tags'],'#mydate'), (['series'],'series_index'), (['*'], 'title')]<br><br>未指定規則的欄位，若為系列藏書則依系列順序排序，否則依書名排序。方括號與圓括號都不可省略，語法如下：<br>    [ ( [欄位清單], 排序欄位 ), ( [欄位清單], 排序欄位 ) ]<br><br>預設為空白清單，表示沒有指定藏書排序規則。 |
| <code>You can control the behavior of double clicks and pressing Enter on the books<br>list. Choices: open_viewer, do_nothing, show_book_details,<br>show_locked_book_details, edit_cell, edit_metadata. Selecting anything other<br>than open_viewer, show_book_details, or show_locked_book_details for double<br>clicks has the side effect of disabling editing a field using a single click.<br>Default: open_viewer for double clicks and do_nothing for Enter.<br>Example: doubleclick_on_library_view = 'do_nothing'<br>You can also control whether the book list scrolls per column/row or<br>per pixel. Default is per pixel.</code> | 控制在書籍清單上按兩下或按 Enter 的行為。可用值如下。<br><br>    open_viewer：開啟閱讀器（預設）。<br>    do_nothing：不執行動作。<br>    show_book_details：顯示書籍詳細資料。<br>    show_locked_book_details：顯示鎖定的書籍詳細資料。<br>    edit_cell：編輯儲存格。<br>    edit_metadata：編輯中繼資料。<br><br>選擇 open_viewer、show_book_details、show_locked_book_details 以外的值，會同時停用以單擊編輯欄位的功能。<br><br>範例：doubleclick_on_library_view = 'do_nothing'<br><br>也可控制書籍清單按項目或按像素捲動；預設按項目捲動。 |
| <code>Right-clicking the "View" button shows a list of recently viewed books. Control<br>how many should be shown, here.</code> | 在「閱讀」按鈕上按右鍵，會顯示最近閱讀過的書籍清單。此設定控制清單顯示的書籍數量。 |
| <code>Change the font size at which book details are rendered in the side panel and<br>comments are rendered in the metadata edit dialog. Set it to a positive or<br>negative number to increase or decrease the font size. Similarly, change the<br>font size of the widget used to converse with AI.</code> | 調整側邊面板中書籍詳細資料，以及中繼資料編輯視窗中評註的字型大小。正數放大，負數縮小。也可用相應設定調整與 AI 對話的元件字型大小。 |
| <code>This means that you can make changes and press Enter and your changes will<br>not be overwritten by a matching completion. However, if you wish to use the<br>completions you will now have to press Tab to select one before pressing<br>Enter. Which technique you prefer will depend on the state of metadata in<br>your library and your personal editing style.<br><br>If preselect_first_completion is False and you want Tab to accept what you<br>typed instead of the first completion then set tab_accepts_uncompleted_text<br>to True. If you do this then to select from the completions you must press<br>the Down or Up arrow keys. The tweak tab_accepts_uncompleted_text is ignored<br>if preselect_first_completion is True</code> | 不預先選取第一個自動補齊項目時，您可以修改文字後直接按 Enter，輸入內容不會被符合的補齊項目覆蓋。若要採用補齊項目，則需先按 Tab 選取，再按 Enter。適合哪種方式，取決於書庫中繼資料的狀況與您的編輯習慣。<br><br>當 preselect_first_completion 為 False 時，若希望 Tab 接受已輸入的文字，而非第一個補齊項目，可將 tab_accepts_uncompleted_text 設為 True。此時必須使用向下或向上方向鍵選取補齊項目。preselect_first_completion 為 True 時，會忽略 tab_accepts_uncompleted_text。 |
| <code>By default, when completing items, calibre will show you all the candidates<br>that start with the text you have already typed. You can instead have it show<br>all candidates that contain the text you have already typed. To do this, set<br>completion_mode to 'contains'. For example, if you type asi it will match both<br>Asimov and Quasimodo, whereas the default behavior would match only Asimov.<br>There is also a 'word-prefix' mode that matches only at the start of words,<br>so typing 'asi' will match Asimov and "Isaac Asimov" but not Quasimodo.<br>Similarly, typing 'cat' will match cathedral and "tabby cat" but not education.<br><br>If completion_mode is 'word-prefix', you can specify additional word break chars<br>with the extra_word_break_chars setting.<br>For example, for extra_word_break_chars = '-' typing 'fic' will match<br>both "Science Fiction" and "Science-Fiction", instead of only the first one.</code> | 預設只顯示以您輸入文字開頭的補齊候選項目。將 completion_mode 設為 'contains'，可改為顯示任何包含該文字的項目。例如輸入 asi 時，可符合 Asimov 和 Quasimodo；預設只符合 Asimov。<br><br>'word-prefix' 模式只比對單字開頭。例如 asi 可符合 Asimov 和 "Isaac Asimov"，不符合 Quasimodo；cat 可符合 cathedral 和 "tabby cat"，不符合 education。<br><br>使用 'word-prefix' 時，可透過 extra_word_break_chars 指定額外的單字分隔字元。例如 extra_word_break_chars = '-' 時，輸入 fic 可同時符合 "Science Fiction" 和 "Science-Fiction"，而非僅符合前者。 |
| <code>The list of libraries in the Copy to library and Quick switch menus are<br>normally sorted by most used. However, if there are more than a certain<br>number of such libraries, the sorting becomes alphabetic. You can set that<br>number here. The default is ten libraries.</code> | 「複製到書庫」與「快速切換」選單中的書庫，通常依使用頻率排序。當書庫數量超過指定門檻時，會改依字母順序排序。可在此設定門檻，預設為十個書庫。 |
| <code>Normally, if you drop any image file in a format known to calibre onto the<br>"Book details" panel, it will be used to set the cover. If you want to store<br>some image types as e-books instead, you can set this tweak.<br>Examples:<br>cover_drop_exclude = {'tiff', 'webp'}</code> | 將 calibre 支援的圖片檔案拖放到「書籍詳細資料」面板時，通常會將它設為封面。若要將某些圖片格式當作電子書檔案儲存，可在此列出格式。<br><br>範例：<br>    cover_drop_exclude = {'tiff', 'webp'} |
| <code>You can ask calibre to not paste some metadata fields when using the<br>Edit metadata-&gt;Copy metadata/Paste metadata actions. For example,<br>exclude_fields_on_paste = ['cover', 'timestamp', '#mycolumn']<br>to prevent pasting of the cover, Date and custom column, mycolumn.<br>You can also add a shortcut in Preferences-&gt;Shortcuts-&gt;Edit metadata<br>to paste metadata ignoring this tweak.</code> | 使用「編輯中繼資料 → 複製中繼資料／貼上中繼資料」時，可指定不貼上的欄位。例如：<br>    exclude_fields_on_paste = ['cover', 'timestamp', '#mycolumn']<br><br>這會排除封面、日期及自訂欄位 mycolumn。也可在「偏好設定 → 快捷鍵 → 編輯中繼資料」中，為忽略此設定的貼上動作指定快捷鍵。 |
| <code>Sets the width of the tab stop in the template editor in "average characters".<br>For example, a value of 1 results in a space with the width of one average character.</code> | 以「平均字元寬度」設定範本編輯器的定位點寬度。例如設為 1 時，一個定位點的寬度相當於一個平均字元的寬度。 |
| <code>Sets the value to use for undefined numbers when sorting.<br>For example, the value -10 sorts undefined numbers as if they were set to -10.<br>Use 'maximum' for the largest possible number. Use 'minimum' for the smallest<br>possible number. Quotes are optional if entering a number.<br>Examples:<br>value_for_undefined_numbers_when_sorting = -100<br>value_for_undefined_numbers_when_sorting = '2'<br>value_for_undefined_numbers_when_sorting = -0.01<br>value_for_undefined_numbers_when_sorting = 'minimum'<br>value_for_undefined_numbers_when_sorting = 'maximum'</code> | 指定排序時將未定義的數值視為多少。例如設為 -10，未定義數值就會當作 -10 排序。'maximum' 表示可用的最大數值，'minimum' 表示可用的最小數值。直接填入數字時，引號可省略。<br><br>範例：<br>    value_for_undefined_numbers_when_sorting = -100<br>    value_for_undefined_numbers_when_sorting = '2'<br>    value_for_undefined_numbers_when_sorting = -0.01<br>    value_for_undefined_numbers_when_sorting = 'minimum'<br>    value_for_undefined_numbers_when_sorting = 'maximum' |
| <code>Allow template database functions in composite columns</code> | 允許在複合欄位使用範本資料庫函式 |
| <code>If True then the template database functions book_values() and book_count()<br>can be used in composite custom columns. Note: setting this tweak to True and<br>using these functions in composites can be very slow.<br>Default: False</code> | 設為 True 時，可在複合自訂欄位中使用 book_values() 和 book_count()。這可能使處理速度大幅降低。預設為 False。 |
| <code>Change the programs that are run when opening files/URLs</code> | 設定開啟檔案或網址時使用的程式 |
| <code>By default, calibre passes URLs to the operating system to open using<br>whatever default programs are configured there. Here you can override<br>that by specifying the program to use, per URL type. For local files,<br>the type is "file" and for web links it is "http*". For example:<br>openers_by_scheme = { "http*": "firefox %u" } will make calibre run Firefox<br>for https://whatever URLs. %u is replaced by the URL to be opened. The scheme<br>takes a glob pattern allowing a single entry to match multiple URL types.</code> | 預設由作業系統的預設程式開啟網址。可依類型指定程式，本機檔案為 "file"，網頁為 "http*"。例如 openers_by_scheme = { "http*": "firefox %u" } 會用 Firefox 開啟網址，%u 會代換成網址。類型支援萬用字元比對。 |
| <code>Set the first day of the week for calendar popups</code> | 設定日曆彈出視窗每週的第一天 |
| <code>It must be one of the values Default, Sunday, Monday, Tuesday, Wednesday,<br>Thursday, Friday, or Saturday, all in English, spelled exactly as shown.</code> | 必須填入 Default、Sunday、Monday、Tuesday、Wednesday、Thursday、Friday 或 Saturday，英文拼字須完全相同。 |
| <code>East Asian language to use for transliteration</code> | 設定東亞文字轉寫使用的基準語言 |
| <code>Setting this tweak will make calibre use the specified language as the "base"<br>language when transliterating East Asian languages to English. This might be<br>useful if you run calibre in English but want text transliterated to<br>Japanese instead of Chinese. The valid values are:<br>'ja' for Japanese<br>'kr' for Korean<br>'vn' for Vietnamese<br>'zh' for Chinese<br>Any other value will use the language set in calibre preferences as the base<br>language. A base language other than those in the above list causes transliteration<br>with a base language of Chinese.<br>Example: east_asian_base_language = 'ja'</code> | 指定將東亞文字轉寫為拉丁字母時使用的基準語言。可填 'ja'（日文）、'kr'（韓文）、'vn'（越南文）或 'zh'（中文）。其他值會採用 calibre 偏好設定的語言；若該語言不在上述清單，則以中文為基準。例如 east_asian_base_language = 'ja'。 |
| <code>Hide AI features</code> | 隱藏 AI 功能 |
| <code>Hide AI features throughout the calibre user interface. Note that AI is<br>already opt-in and no AI related code is even loaded until the user configures some<br>AI backend. This tweak exists simply to hide a few menu entries and the like<br>that mention AI.</code> | 隱藏 calibre 介面中提及 AI 的選單項目。AI 功能本來就需要使用者自行啟用，設定 AI 後端之前也不會載入相關程式碼。 |
| <code>Control GPU usage in Qt WebEngine</code> | 控制 Qt WebEngine 使用 GPU |
| <code>Qt WebEngine is the library that is used to render content in the calibre<br>viewer and editor. It can optionally use the GPU for enhanced performance,<br>however, this can cause crashes/black screens on some older systems, so it<br>is disabled by default. In normal usage, the performance difference is not<br>noticeable anyway.</code> | Qt WebEngine 用於顯示 calibre 閱讀器與編輯器的內容。使用 GPU 可以提高效能，但某些舊系統可能當機或黑畫面，因此預設停用。一般使用時通常感覺不到效能差異。 |
