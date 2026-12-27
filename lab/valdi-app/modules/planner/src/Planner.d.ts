/**
 * @ExportModule
 */

/** The `count` frames in the order they are wanted around `shown`: nearest first, the later first at equal distance. */
export const want: (shown: number, count: number) => number[];

/** Writes `line` to `$HOME/Documents/planner.txt`, the app's own files on iOS; throws where there is no such folder. */
export const keep: (line: string) => void;
