from dify_plugin import DifyPluginEnv, Plugin

# Imports and long transcriptions can take a couple of minutes.
plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT=300))

if __name__ == "__main__":
    plugin.run()
