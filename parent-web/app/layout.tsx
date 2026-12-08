import type { Metadata } from "next";
import "./style.css";

export const metadata: Metadata = {
  title: "Lumi | Trang phụ huynh",
  description: "Theo dõi buổi học và điều khiển đèn Lumi.",
  robots: { index: false, follow: false },
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="vi"><head><link rel="stylesheet" href="/fonts/fonts.css" /></head><body>{children}</body></html>;
}
