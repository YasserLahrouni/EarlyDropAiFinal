import { useState, useEffect } from "react";
import { api } from "@/lib/api";
import type { StudentWithRisk, DashboardStats } from "@/types";
import StatsCards from "@/components/dashboard/StatsCards";
import StudentTable from "@/components/dashboard/StudentTable";
import RiskDistribution from "@/components/dashboard/RiskDistribution";
import { FILIERES } from "@/types";

export default function Dashboard() {
  const [students, setStudents] = useState<StudentWithRisk[]>([]);
  const [loading, setLoading] = useState(true);
  const [filiereFilter, setFiliereFilter] = useState("all");

  useEffect(() => {
    api.getEtudiants()
      .then(setStudents)
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  const filtered = filiereFilter === "all" 
    ? students 
    : students.filter(s => s.filiere === filiereFilter);

  const stats: DashboardStats = {
    total_etudiants: students.length,
    stable: students.filter(s => s.derniere_prediction?.niveau_risque === 0).length,
    warning: students.filter(s => s.derniere_prediction?.niveau_risque === 1).length,
    critical: students.filter(s => s.derniere_prediction?.niveau_risque === 2).length,
  };

  if (loading) return <div className="p-8 text-center">Chargement du dashboard...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-foreground">Dashboard</h1>
        <p className="text-sm text-muted-foreground">Vue d'ensemble du risque d'abandon scolaire ({students.length} étudiants)</p>
      </div>

      <div className="flex gap-3">
        <select
          value={filiereFilter}
          onChange={(e) => setFiliereFilter(e.target.value)}
          className="rounded-lg border border-input bg-background px-3 py-2 text-sm"
        >
          <option value="all">Toutes les filières</option>
          {FILIERES.map(f => <option key={f} value={f}>{f}</option>)}
        </select>
      </div>

      <StatsCards stats={stats} />
      
      <RiskDistribution stats={stats} students={filtered} />

      <StudentTable students={filtered} />
    </div>
  );
}
