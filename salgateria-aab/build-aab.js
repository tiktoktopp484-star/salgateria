const { init } = require('@bubblewrap/core/lib/init');
const { JdkHelper } = require('@bubblewrap/core/lib/jdk');
const { Config } = require('@bubblewrap/core/lib/config');
const path = require('path');

async function main() {
  const dir = process.cwd();
  const manifestUrl = 'https://salgateria.onrender.com/manifest.json';

  const config = new Config(dir);
  await config.readOrCreate();

  const jdkPath = path.join(require('os').homedir(), '.bubblewrap', 'jdk');
  const jdk = new JdkHelper(jdkPath);

  console.log('Initializing Bubblewrap project...');
  await init(dir, manifestUrl, jdk);
  console.log('Done!');

  console.log('Building AAB...');
  const { build } = require('@bubblewrap/core/lib/build');
  await build(dir, jdk);
  console.log('AAB generated!');
}

main().catch(console.error);
