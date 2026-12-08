import { cp } from "node:fs/promises";

await cp(new URL("../parent-web/public/", import.meta.url), new URL("../public/", import.meta.url), { recursive: true });
