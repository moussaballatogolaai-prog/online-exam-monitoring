"use client";

// NOUVEAU: Composant pour upload multiple d'images (enrollment facial)
import { Image as ImageIcon, Upload, X } from "lucide-react";
import { useRef, useState } from "react";
import { toast } from "sonner";
import Button from "./Button";

interface ImageUploadProps {
  onImagesChange: (files: File[]) => void;
  minImages?: number;
  maxImages?: number;
  existingImages?: number;
}

export default function ImageUpload({
  onImagesChange,
  minImages = 5,
  maxImages = 10,
  existingImages = 0,
}: ImageUploadProps) {
  const [previews, setPreviews] = useState<string[]>([]);
  const [files, setFiles] = useState<File[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = Array.from(e.target.files || []);

    if (files.length + selectedFiles.length > maxImages) {
      toast.error(`Maximum ${maxImages} images autorisées`);
      return;
    }

    // Valider que ce sont bien des images
    const validFiles = selectedFiles.filter((file) => {
      if (!file.type.startsWith("image/")) {
        toast.error(`${file.name} n&apos;est pas une image valide`);
        return false;
      }
      if (file.size > 5 * 1024 * 1024) {
        // 5MB max
        toast.error(`${file.name} est trop volumineux (max 5MB)`);
        return false;
      }
      return true;
    });

    const newFiles = [...files, ...validFiles];
    setFiles(newFiles);
    onImagesChange(newFiles);

    // Créer les previews
    validFiles.forEach((file) => {
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreviews((prev) => [...prev, reader.result as string]);
      };
      reader.readAsDataURL(file);
    });
  };

  const removeImage = (index: number) => {
    const newFiles = files.filter((_, i) => i !== index);
    const newPreviews = previews.filter((_, i) => i !== index);

    setFiles(newFiles);
    setPreviews(newPreviews);
    onImagesChange(newFiles);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const droppedFiles = Array.from(e.dataTransfer.files);

    if (files.length + droppedFiles.length > maxImages) {
      toast.error(`Maximum ${maxImages} images autorisées`);
      return;
    }

    // Simuler un événement de changement
    const input = fileInputRef.current;
    if (input) {
      const dataTransfer = new DataTransfer();
      droppedFiles.forEach((file) => dataTransfer.items.add(file));
      input.files = dataTransfer.files;
      handleFileChange({ target: input } as any);
    }
  };

  const totalImages = existingImages + files.length;
  const needsMore = totalImages < minImages;

  return (
    <div className="space-y-4">
      {/* Zone de drop */}
      <div
        onDrop={handleDrop}
        onDragOver={(e) => e.preventDefault()}
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          needsMore
            ? "border-red-300 bg-red-50"
            : "border-gray-300 hover:border-primary-400 hover:bg-gray-50"
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept="image/*"
          onChange={handleFileChange}
          className="hidden"
        />

        <Upload
          className={`w-12 h-12 mx-auto mb-4 ${needsMore ? "text-red-400" : "text-gray-400"}`}
        />

        <p className="text-sm font-medium text-gray-700 mb-2">
          Glissez vos images ici ou cliquez pour parcourir
        </p>

        <p className="text-xs text-gray-500 mb-4">
          PNG, JPG jusqu&apos;à 5MB • {minImages} images minimum requises
        </p>

        <Button
          type="button"
          variant={needsMore ? "danger" : "primary"}
          size="sm"
          onClick={() => fileInputRef.current?.click()}
        >
          <Upload className="w-4 h-4 mr-2" />
          Sélectionner des images
        </Button>

        <div className="mt-4">
          <p
            className={`text-sm font-semibold ${
              needsMore ? "text-red-600" : "text-green-600"
            }`}
          >
            {totalImages} / {minImages} images
            {needsMore && ` (encore ${minImages - totalImages} requises)`}
          </p>
        </div>
      </div>

      {/* Previews */}
      {previews.length > 0 && (
        <div className="grid grid-cols-3 gap-4">
          {previews.map((preview, index) => (
            <div key={index} className="relative group">
              <img
                src={preview}
                alt={`Preview ${index + 1}`}
                className="w-full h-32 object-cover rounded-lg border-2 border-gray-200"
              />
              <button
                type="button"
                onClick={() => removeImage(index)}
                className="absolute top-2 right-2 bg-red-500 text-white rounded-full p-1 opacity-0 group-hover:opacity-100 transition-opacity"
              >
                <X className="w-4 h-4" />
              </button>
              <div className="absolute bottom-2 left-2 bg-black bg-opacity-50 text-white text-xs px-2 py-1 rounded">
                Image {index + 1}
              </div>
            </div>
          ))}
        </div>
      )}

      {existingImages > 0 && (
        <div className="flex items-center gap-2 text-sm text-gray-600 bg-blue-50 p-3 rounded">
          <ImageIcon className="w-4 h-4 text-blue-600" />
          <span>
            {existingImages} image{existingImages > 1 ? "s" : ""} déjà
            enregistrée{existingImages > 1 ? "s" : ""}
          </span>
        </div>
      )}
    </div>
  );
}
