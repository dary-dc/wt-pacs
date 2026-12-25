/** The decoders' builds as viewer.js asks them: none in a page whose app decodes. docs/native/evidence/under-page-whole.md */
export const built = (name) => Promise.resolve({ decodedBy: "the app", name });
