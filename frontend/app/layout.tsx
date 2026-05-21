import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "AI Farm Management",
  description: "Intelligent Farm Monitoring System",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
