'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { certificatesApi } from '@/lib/api';
import { Award, CheckCircle, XCircle } from 'lucide-react';

interface CertData {
  student_name: string;
  course_title: string;
  instructor_name: string;
  completion_date: string;
  certificate_number: string;
  issued_at: string;
}

export default function VerifyCertificatePage() {
  const { id } = useParams<{ id: string }>();
  const [cert, setCert] = useState<CertData | null>(null);
  const [verified, setVerified] = useState<boolean | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    certificatesApi.verify(id)
      .then(res => {
        setCert(res.data.certificate);
        setVerified(res.data.verified);
      })
      .catch(() => setVerified(false))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return <div className="flex items-center justify-center py-20"><div className="animate-spin h-8 w-8 border-4 border-indigo-600 border-t-transparent rounded-full" /></div>;
  }

  return (
    <div className="max-w-lg mx-auto px-4 py-16 text-center">
      {verified && cert ? (
        <>
          <div className="inline-flex p-4 bg-green-100 rounded-full mb-6">
            <CheckCircle className="h-12 w-12 text-green-600" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Certificate Verified ✓</h1>
          <p className="text-gray-500 mb-8">This certificate is authentic and was issued by Dosera.</p>
          <div className="bg-white border-2 border-green-200 rounded-xl p-8 text-left">
            <Award className="h-10 w-10 text-indigo-600 mx-auto mb-4" />
            <div className="text-center mb-6">
              <p className="text-sm text-gray-500">Certificate of Completion</p>
              <p className="text-2xl font-bold text-gray-900 mt-1">{cert.student_name}</p>
            </div>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between"><span className="text-gray-500">Course</span><span className="font-medium">{cert.course_title}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">Instructor</span><span className="font-medium">{cert.instructor_name}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">Completed</span><span className="font-medium">{cert.completion_date}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">Certificate ID</span><span className="font-mono text-xs">{cert.certificate_number}</span></div>
            </div>
          </div>
        </>
      ) : (
        <>
          <div className="inline-flex p-4 bg-red-100 rounded-full mb-6">
            <XCircle className="h-12 w-12 text-red-600" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Certificate Not Found</h1>
          <p className="text-gray-500">This certificate could not be verified. It may be invalid or revoked.</p>
        </>
      )}
    </div>
  );
}
