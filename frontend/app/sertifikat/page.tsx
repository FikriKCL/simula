import VerifyForm from "./VerifyForm";

export const metadata = { title: "Cek Sertifikat" };

export default async function Page({ searchParams }: { searchParams: Promise<{ kode?: string | string[] }> }) {
  const { kode } = await searchParams;
  return <VerifyForm initial={typeof kode === "string" ? kode : ""} />;
}
