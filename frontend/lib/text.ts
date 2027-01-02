/** "1 slide", "2 slides" - the result summary counts real slides, and one is singular. */
export function countLabel(count: number, noun: string): string {
  return `${count} ${noun}${count === 1 ? "" : "s"}`;
}
