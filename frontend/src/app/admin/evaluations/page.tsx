"use client";

// COMPLET: Gestion évaluations avec inscription d'étudiants
import Button from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import Modal from "@/components/ui/Modal";
import api from "@/lib/api";
import { formatDate, formatDuration } from "@/lib/utils";
import {
  ArrowLeft,
  Calendar,
  Clock,
  Plus,
  Trash2,
  UserPlus,
  Users,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

export default function AdminEvaluationsPage() {
  const router = useRouter();

  const [evaluations, setEvaluations] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showStudentsModal, setShowStudentsModal] = useState(false);
  const [selectedEvaluation, setSelectedEvaluation] = useState<any>(null);

  const fetchEvaluations = useCallback(async () => {
    try {
      const { data } = await api.get("/api/admin/evaluations");
      setEvaluations(data.evaluations);
    } catch (error) {
      toast.error("Erreur lors du chargement des évaluations");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchEvaluations();
  }, [fetchEvaluations]);

  const handleDeleteEvaluation = async (evalId: number, evalName: string) => {
    const confirm = window.confirm(
      `Êtes-vous sûr de vouloir supprimer "${evalName}" ?`,
    );
    if (!confirm) return;

    try {
      const { data } = await api.delete(`/api/admin/evaluations/${evalId}`);

      if (data.success) {
        toast.success("Évaluation supprimée avec succès");
        fetchEvaluations();
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la suppression",
      );
    }
  };

  const handleManageStudents = async (evaluation: any) => {
    try {
      // Récupérer les détails complets de l'évaluation
      const { data } = await api.get(`/api/admin/evaluations/${evaluation.id}`);
      setSelectedEvaluation(data);
      setShowStudentsModal(true);
    } catch (error: any) {
      toast.error("Erreur lors du chargement des détails");
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Chargement...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <Button
            variant="ghost"
            onClick={() => router.push("/dashboard/admin")}
            className="mb-4"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Retour au dashboard
          </Button>

          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Gestion des évaluations
              </h1>
              <p className="text-gray-500 mt-1">
                {evaluations.length} évaluation
                {evaluations.length > 1 ? "s" : ""} au total
              </p>
            </div>

            <Button onClick={() => setShowCreateModal(true)}>
              <Plus className="w-4 h-4 mr-2" />
              Nouvelle évaluation
            </Button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {evaluations.map((evaluation) => (
            <Card
              key={evaluation.id}
              className="hover:shadow-lg transition-shadow"
            >
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <CardTitle className="text-lg mb-2">
                      {evaluation.nom}
                    </CardTitle>
                    <span
                      className={`px-2 py-1 text-xs rounded-full font-semibold ${
                        evaluation.etat === "planifie"
                          ? "bg-green-100 text-green-700"
                          : "bg-red-100 text-red-700"
                      }`}
                    >
                      {evaluation.etat}
                    </span>
                  </div>

                  <div className="flex gap-1">
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => handleManageStudents(evaluation)}
                      title="Gérer les étudiants"
                    >
                      <UserPlus className="w-4 h-4" />
                    </Button>
                    <Button
                      size="sm"
                      variant="danger"
                      onClick={() =>
                        handleDeleteEvaluation(evaluation.id, evaluation.nom)
                      }
                    >
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Calendar className="w-4 h-4" />
                    <span>{formatDate(evaluation.date)}</span>
                  </div>

                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Clock className="w-4 h-4" />
                    <span>{formatDuration(evaluation.duree)}</span>
                  </div>

                  <div className="flex items-center gap-2 text-sm">
                    <Users className="w-4 h-4 text-blue-600" />
                    <span className="font-semibold text-blue-600">
                      {evaluation.students_count} étudiant
                      {evaluation.students_count > 1 ? "s" : ""}
                    </span>
                  </div>

                  <div className="pt-3 border-t">
                    <p className="text-xs text-gray-500">
                      {evaluation.sessions_count || 0} session
                      {evaluation.sessions_count > 1 ? "s" : ""}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {evaluations.length === 0 && (
          <Card>
            <CardContent className="py-12 text-center">
              <Calendar className="w-12 h-12 mx-auto text-gray-400 mb-4" />
              <p className="text-gray-500 mb-4">Aucune évaluation créée</p>
              <Button onClick={() => setShowCreateModal(true)}>
                <Plus className="w-4 h-4 mr-2" />
                Créer la première évaluation
              </Button>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Modal création */}
      {showCreateModal && (
        <CreateEvaluationModal
          onClose={() => setShowCreateModal(false)}
          onSuccess={() => {
            setShowCreateModal(false);
            fetchEvaluations();
          }}
        />
      )}

      {/* Modal gestion étudiants */}
      {showStudentsModal && selectedEvaluation && (
        <ManageStudentsModal
          evaluation={selectedEvaluation}
          onClose={() => {
            setShowStudentsModal(false);
            setSelectedEvaluation(null);
          }}
          onSuccess={() => {
            fetchEvaluations();
          }}
        />
      )}
    </div>
  );
}

// Modal création évaluation
function CreateEvaluationModal({
  onClose,
  onSuccess,
}: {
  onClose: () => void;
  onSuccess: () => void;
}) {
  const [nom, setNom] = useState("");
  const [date, setDate] = useState("");
  const [duree, setDuree] = useState(60);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const { data } = await api.post("/api/admin/evaluations", {
        nom,
        date: new Date(date).toISOString(),
        duree,
      });

      if (data.success || data.id) {
        toast.success("Évaluation créée avec succès");
        onSuccess();
      }
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Erreur lors de la création");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Modal isOpen={true} onClose={onClose} title="Créer une évaluation">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Nom de l&apos;évaluation
          </label>
          <input
            type="text"
            value={nom}
            onChange={(e) => setNom(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            placeholder="Ex: Examen final de mathématiques"
            required
            minLength={3}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Date et heure
          </label>
          <input
            type="datetime-local"
            value={date}
            onChange={(e) => setDate(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Durée (minutes)
          </label>
          <input
            type="number"
            value={duree}
            onChange={(e) => setDuree(parseInt(e.target.value))}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            min={1}
            required
          />
        </div>

        <div className="flex gap-2 pt-4">
          <Button type="submit" className="flex-1" isLoading={isLoading}>
            Créer
          </Button>
          <Button
            type="button"
            variant="ghost"
            onClick={onClose}
            disabled={isLoading}
          >
            Annuler
          </Button>
        </div>
      </form>
    </Modal>
  );
}

// NOUVEAU: Modal pour gérer les étudiants d'une évaluation
function ManageStudentsModal({
  evaluation,
  onClose,
  onSuccess,
}: {
  evaluation: any;
  onClose: () => void;
  onSuccess: () => void;
}) {
  const [allStudents, setAllStudents] = useState<any[]>([]);
  const [selectedStudents, setSelectedStudents] = useState<number[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isFetching, setIsFetching] = useState(true);

  useEffect(() => {
    fetchAllStudents();
  }, []);

  const fetchAllStudents = async () => {
    try {
      const { data } = await api.get("/api/admin/users");
      const students = data.users.filter((u: any) => u.role === "STUDENT");
      setAllStudents(students);

      // Pré-sélectionner les étudiants déjà inscrits
      const enrolledIds = evaluation.students?.map((s: any) => s.id) || [];
      setSelectedStudents(enrolledIds);
    } catch (error) {
      toast.error("Erreur lors du chargement des étudiants");
    } finally {
      setIsFetching(false);
    }
  };

  const toggleStudent = (studentId: number) => {
    setSelectedStudents((prev) =>
      prev.includes(studentId)
        ? prev.filter((id) => id !== studentId)
        : [...prev, studentId],
    );
  };

  const handleSave = async () => {
    setIsLoading(true);

    try {
      // Inscrire les nouveaux étudiants
      const newStudents = selectedStudents.filter(
        (id) => !evaluation.students?.some((s: any) => s.id === id),
      );

      if (newStudents.length > 0) {
        await api.post(`/api/admin/evaluations/${evaluation.id}/students`, {
          user_ids: newStudents,
        });
      }

      // Désinscrire les étudiants retirés
      const removedStudents =
        evaluation.students
          ?.filter((s: any) => !selectedStudents.includes(s.id))
          .map((s: any) => s.id) || [];

      for (const studentId of removedStudents) {
        await api.delete(
          `/api/admin/evaluations/${evaluation.id}/students/${studentId}`,
        );
      }

      toast.success("Étudiants mis à jour avec succès");
      onSuccess();
      onClose();
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la mise à jour",
      );
    } finally {
      setIsLoading(false);
    }
  };

  if (isFetching) {
    return (
      <Modal
        isOpen={true}
        onClose={onClose}
        title="Gérer les étudiants"
        size="lg"
      >
        <div className="py-12 text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Chargement...</p>
        </div>
      </Modal>
    );
  }

  return (
    <Modal
      isOpen={true}
      onClose={onClose}
      title={`Gérer les étudiants - ${evaluation.nom}`}
      size="lg"
    >
      <div className="space-y-4">
        <div className="bg-blue-50 p-4 rounded-lg">
          <p className="text-sm text-blue-800">
            <Users className="w-4 h-4 inline mr-2" />
            {selectedStudents.length} étudiant
            {selectedStudents.length > 1 ? "s" : ""} sélectionné
            {selectedStudents.length > 1 ? "s" : ""}
          </p>
        </div>

        <div className="max-h-96 overflow-y-auto space-y-2">
          {allStudents.map((student) => {
            const isSelected = selectedStudents.includes(student.id);

            return (
              <div
                key={student.id}
                onClick={() => toggleStudent(student.id)}
                className={`p-4 rounded-lg border-2 cursor-pointer transition-colors ${
                  isSelected
                    ? "border-primary-500 bg-primary-50"
                    : "border-gray-200 hover:border-gray-300"
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div
                      className={`w-5 h-5 rounded border-2 flex items-center justify-center ${
                        isSelected
                          ? "border-primary-600 bg-primary-600"
                          : "border-gray-300"
                      }`}
                    >
                      {isSelected && (
                        <svg
                          className="w-3 h-3 text-white"
                          fill="currentColor"
                          viewBox="0 0 20 20"
                        >
                          <path
                            fillRule="evenodd"
                            d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                            clipRule="evenodd"
                          />
                        </svg>
                      )}
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">{student.nom}</p>
                      <p className="text-sm text-gray-500">
                        {student.matricule}
                      </p>
                    </div>
                  </div>
                  {student.face_enrolled && (
                    <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded">
                      ✓ Visage enregistré
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        <div className="flex gap-2 pt-4 border-t">
          <Button
            onClick={handleSave}
            className="flex-1"
            isLoading={isLoading}
            disabled={selectedStudents.length === 0}
          >
            Enregistrer ({selectedStudents.length})
          </Button>
          <Button variant="ghost" onClick={onClose} disabled={isLoading}>
            Annuler
          </Button>
        </div>
      </div>
    </Modal>
  );
}
