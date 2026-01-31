"use client";

// Layout pour routes admin uniquement
// CHANGEMENT : Vérifie le rôle ADMIN
import Navbar from "@/components/layout/Navbar";
import ProtectedLayout from "@/components/layout/ProtectedLayout";

export default function AdminGroupLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <ProtectedLayout requireRole="ADMIN">
      <Navbar />
      {children}
    </ProtectedLayout>
  );
}
