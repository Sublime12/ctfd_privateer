export function assertNever(x: never): never {
  throw new Error('Unexpected value (should be never): ' + JSON.stringify(x));
}
