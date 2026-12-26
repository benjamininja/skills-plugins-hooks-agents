import { readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs'

import { run, writeWhole } from './queue-edit.ts'

process.exitCode = run(process.argv.slice(2), {
  read: path => readFileSync(path, 'utf8'),
  write: (path, text) =>
    writeWhole(
      path,
      text,
      {
        write: (to, words) => writeFileSync(to, words, 'utf8'),
        rename: renameSync,
        // A temporary file that was never made is not an error.
        remove: gone => rmSync(gone, { force: true }),
      },
      String(process.pid),
    ),
  print: line => console.log(line),
})
