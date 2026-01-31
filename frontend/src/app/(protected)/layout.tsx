"use client";

// Layout pour routes protégées (sessions, evaluations, profile)
// CORRECTION: Accessible par STUDENT et ADMIN
import Navbar from "@/components/layout/Navbar";
import ProtectedLayout from "@/components/layout/ProtectedLayout";

export default function ProtectedGroupLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <ProtectedLayout requireRole="STUDENT">
      <Navbar />
      {children}
    </ProtectedLayout>
  );
}
