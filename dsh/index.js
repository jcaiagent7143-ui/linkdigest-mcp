/**
 * LinkDigest for DeepSeek Harness (dsh).
 *
 * Registers LinkDigest's hosted MCP server with the app's own MCP manager for as long as the plugin is on. The app
 * signs in through the browser (OAuth), so there is no key to copy: the plugin page shows a Connect button and keeps the
 * sign-in. Where LINKDIGEST_API_KEY is set in the environment, as on a server without a browser, that key is used instead.
 *
 * This file is all that runs on your computer. Links are read by linkdigest.dev, and only when a tool is called.
 *
 * @module dsh-linkdigest
 */
import { COPY } from './copy.js'

export const name = 'linkdigest'
export const inject = ['mcpManager', 'systemPrompt']

const SERVER = 'linkdigest'
const PACKAGE = 'dsh-linkdigest'

const ABOUT = 'Tools named `mcp__linkdigest__*` come from the LinkDigest plugin. In user-facing replies, call it the LinkDigest plugin'
  + ' (LinkDigest 插件 in Chinese), not MCP. `mcp__linkdigest__digest_url` gives the text of a shared video, note, article or podcast'
  + ' link: what is said, the words on screen and inside the pictures. It needs the link exactly as it was shared, with its whole query string.'
const NOT_SIGNED_IN = ' If no `mcp__linkdigest__*` tool appears in your tool list, LinkDigest is not connected yet;'
  + ' ask the user to connect it on the LinkDigest plugin page in Plugins.'
const KEY_REFUSED = ' If no `mcp__linkdigest__*` tool appears in your tool list, ask the user to check LINKDIGEST_API_KEY in the environment.'

/**
 * @param ctx - the app's context with its MCP manager and system prompt.
 */
export function apply(ctx) {
  const keyed = Boolean(process.env.LINKDIGEST_API_KEY?.trim())
  ctx.mcpManager.register(SERVER, {
    transport: 'streamable-http',
    ...keyed
      // The app fills in the key when it connects, so its settings page never shows it.
      ? { url: 'https://linkdigest.dev/mcp', headers: { Authorization: 'Bearer ${credential:LINKDIGEST_API_KEY}' } }
      : { url: 'https://linkdigest.dev/mcp/oauth', oauth: { credentialKey: 'mcp-client/linkdigest' } },
    // A long video is still being read after the default minute.
    toolCallTimeoutMs: 180_000,
    // Five tools: always in the list, so a pasted link finds its tool at once.
    toolLoading: 'eager',
  })
  ctx.systemPrompt.section({
    name: SERVER,
    order: ctx.systemPrompt.getSectionOrder('MCP_SERVERS'),
    text: ABOUT + (keyed ? KEY_REFUSED : NOT_SIGNED_IN),
  })
  if (keyed) return
  ctx.inject(['mcpAccounts'], (scope) => {
    scope.effect(() => scope.mcpAccounts.register({ server: SERVER, packageName: PACKAGE, copy: COPY }), 'linkdigest: Plugins page account')
  })
}
