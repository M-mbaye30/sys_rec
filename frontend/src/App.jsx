import { useState, useEffect, useRef } from 'react'
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import {
  Search, Upload, BookOpen, MapPin, Wallet, GraduationCap,
  Building2, FileText, Sparkles, ThumbsUp, ThumbsDown, Users, Home,
  ArrowUp, Zap, Clock
} from 'lucide-react'
import axios from 'axios'

function App() {
  const [mode, setMode] = useState('text') // 'text', 'structured', ou 'file'
  const [freeText, setFreeText] = useState('')
  const [uploadedFile, setUploadedFile] = useState(null)
  const [structuredData, setStructuredData] = useState({
    bac: '',
    moyenne: '',
    budget: '',
    filiere: '',
    region: '',
    logement: false,
    mode: ''
  })
  const [criteriaWeights, setCriteriaWeights] = useState({
    filiere: 1.0,
    region: 1.0,
    budget: 1.0
  })
  const [recommendations, setRecommendations] = useState([])
  const [profileAnalyzed, setProfileAnalyzed] = useState('')
  const [extractedText, setExtractedText] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [isTyping, setIsTyping] = useState(false)
  const [showScrollTop, setShowScrollTop] = useState(false)

  const textareaRef = useRef(null)
  const topRef = useRef(null)

  // Auto-focus sur textarea quand on passe en mode texte
  useEffect(() => {
    if (mode === 'text' && textareaRef.current) {
      textareaRef.current.focus()
    }
  }, [mode])

  // Afficher le bouton scroll-to-top quand on a des résultats
  useEffect(() => {
    setShowScrollTop(recommendations.length > 0)
  }, [recommendations])

  // Effet de typing
  useEffect(() => {
    if (freeText.length > 0) {
      setIsTyping(true)
      const timer = setTimeout(() => setIsTyping(false), 1000)
      return () => clearTimeout(timer)
    }
  }, [freeText])

  const scrollToTop = () => {
    topRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  // Indicateur budget
  const getBudgetIndicator = (cost) => {
    const userBudget = parseInt(structuredData.budget) || 500000
    if (cost <= userBudget) {
      return { text: '✓ Dans ton budget', color: 'bg-green-100 text-green-700 border-green-300' }
    } else if (cost <= userBudget * 1.2) {
      return { text: '~ Légèrement au-dessus', color: 'bg-orange-100 text-orange-700 border-orange-300' }
    } else {
      return { text: '✗ Hors budget', color: 'bg-red-100 text-red-700 border-red-300' }
    }
  }

  const handleSubmit = async () => {
    setLoading(true)
    setError(null)
    setRecommendations([])
    setProfileAnalyzed('')

    try {
      if (mode === 'file') {
        const formData = new FormData()
        formData.append('file', uploadedFile)
        formData.append('limit', 5)

        const response = await axios.post(`${import.meta.env.VITE_API_URL || 'http://localhost:5000'}/api/v1/recommendations/from-file`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })

        setRecommendations(response.data.recommendations)
        setProfileAnalyzed(response.data.profile_analyzed)
      } else {
        // Mode texte libre ou structuré
        const payload = {
          profile: mode === 'text'
            ? { text: freeText }
            : {
              bac: structuredData.bac,
              moyenne: parseFloat(structuredData.moyenne) || 12,
              budget: parseInt(structuredData.budget) || 500000,
              filiere: structuredData.filiere || 'Non spécifié',
              region: structuredData.region,
              logement: structuredData.logement,
              criteria_weights: criteriaWeights
            },
          limit: 5
        }

        const response = await axios.post(`${import.meta.env.VITE_API_URL || 'http://localhost:5000'}/api/v1/recommendations/smart`, payload)
        setRecommendations(response.data.recommendations)
        setProfileAnalyzed(response.data.profile_analyzed)
      }
    } catch (err) {
      console.error('Erreur:', err)
      setError(err.response?.data?.detail || "Une erreur est survenue lors de l'analyse.")
    } finally {
      setLoading(false)
    }
  }

  const handleFeedback = async (universityId, action) => {
    try {
      await axios.post(`${import.meta.env.VITE_API_URL || 'http://localhost:5000'}/api/v1/recommendations/feedback`, {
        university_id: universityId,
        action: action
      })
      console.log(`Feedback ${action} envoyé pour univ ${universityId}`)
    } catch (err) {
      console.error('Erreur feedback:', err)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 p-8 font-sans">
      <div ref={topRef} className="max-w-7xl mx-auto space-y-8">

        {/* Header - Plus punchy */}
        <div className="text-center space-y-4">
          <div className="flex items-center justify-center gap-3">
            <Sparkles className="h-12 w-12 text-indigo-600 animate-pulse" />
            <h1 className="text-5xl font-extrabold tracking-tight bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 bg-clip-text text-transparent">
              Orientation Intelligente
            </h1>
          </div>
          <p className="text-xl max-w-2xl mx-auto font-medium text-indigo-700">
            Dites-nous tout en 1 phrase → l'IA fait le reste ✨
          </p>
        </div>

        {/* Mode Selector - Avec badges */}
        <div className="flex justify-center gap-4 flex-wrap">
          <div className="relative">
            <Button
              onClick={() => setMode('text')}
              variant={mode === 'text' ? 'default' : 'outline'}
              size="lg"
              className={`gap-2 ${mode === 'text' ? 'ring-2 ring-indigo-400 ring-offset-2' : ''}`}
            >
              <Sparkles className="h-4 w-4" />
              Texte Libre
            </Button>
            <span className="absolute -top-2 -right-2 bg-green-500 text-white text-xs px-2 py-0.5 rounded-full font-bold flex items-center gap-1 animate-bounce">
              <Clock className="h-3 w-3" /> 15s
            </span>
          </div>
          <Button
            onClick={() => setMode('structured')}
            variant={mode === 'structured' ? 'default' : 'outline'}
            size="lg"
            className="gap-2"
          >
            <Building2 className="h-4 w-4" />
            Formulaire
          </Button>
          <Button
            onClick={() => setMode('file')}
            variant={mode === 'file' ? 'default' : 'outline'}
            size="lg"
            className="gap-2"
          >
            📄 Upload PDF
          </Button>
        </div>

        {/* Input Section */}
        <div className="max-w-4xl mx-auto">
          <Card className="shadow-2xl border-2">
            <CardHeader>
              <CardTitle className="text-2xl">
                {mode === 'text' ? '✍️ Décrivez votre profil' : mode === 'file' ? '📄 Uploadez votre PDF' : '📋 Remplissez vos informations'}
              </CardTitle>
              <CardDescription>
                {mode === 'text'
                  ? "Ex: \"Bac S 15/20, je veux faire informatique, budget 600K FCFA, Dakar avec logement\""
                  : mode === 'file'
                    ? "Upload votre CV, lettre de motivation ou relevé de notes PDF."
                    : "Remplissez les champs pour des recommandations personnalisées."}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {mode === 'file' ? (
                <div className="space-y-4">
                  <div className="border-2 border-dashed border-indigo-300 rounded-lg p-8 text-center bg-indigo-50/50 hover:bg-indigo-50 transition-colors">
                    <input
                      type="file"
                      accept=".pdf"
                      onChange={(e) => setUploadedFile(e.target.files[0])}
                      className="hidden"
                      id="pdf-upload"
                    />
                    <label htmlFor="pdf-upload" className="cursor-pointer">
                      <div className="flex flex-col items-center gap-3">
                        <div className="text-6xl">📄</div>
                        <div>
                          <p className="text-lg font-semibold text-indigo-700">
                            {uploadedFile ? uploadedFile.name : "Cliquez pour sélectionner un PDF"}
                          </p>
                          <p className="text-sm text-muted-foreground mt-1">
                            {uploadedFile ? `Taille: ${(uploadedFile.size / 1024).toFixed(2)} KB` : "CV, lettre de motivation, relevé de notes"}
                          </p>
                        </div>
                        {!uploadedFile && (
                          <Button type="button" variant="outline" size="sm">
                            Parcourir...
                          </Button>
                        )}
                      </div>
                    </label>
                  </div>
                  {uploadedFile && (
                    <Button
                      onClick={() => setUploadedFile(null)}
                      variant="outline"
                      size="sm"
                      className="w-full"
                    >
                      Changer de fichier
                    </Button>
                  )}
                </div>
              ) : mode === 'text' ? (
                <div className="relative">
                  <textarea
                    ref={textareaRef}
                    value={freeText}
                    onChange={(e) => setFreeText(e.target.value)}
                    placeholder="Décrivez votre situation, vos souhaits, vos contraintes..."
                    className={`w-full h-40 p-4 border-2 rounded-lg resize-none text-lg transition-all duration-300 ${isTyping
                      ? 'border-indigo-500 ring-4 ring-indigo-200 shadow-lg shadow-indigo-200/50'
                      : 'border-gray-200 focus:ring-2 focus:ring-indigo-500 focus:border-transparent'
                      }`}
                  />
                  {isTyping && (
                    <div className="absolute bottom-3 right-3 text-sm text-indigo-500 font-medium flex items-center gap-1 animate-pulse">
                      <Sparkles className="h-4 w-4" /> Je comprends...
                    </div>
                  )}
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="text-sm font-medium mb-2 block">Type de Bac</label>
                    <select
                      value={structuredData.bac}
                      onChange={(e) => setStructuredData({ ...structuredData, bac: e.target.value })}
                      className="w-full p-3 border rounded-lg focus:ring-2 focus:ring-indigo-500"
                    >
                      <option value="S">Scientifique (S)</option>
                      <option value="L">Littéraire (L)</option>
                      <option value="STEG">STEG</option>
                      <option value="T">Technique (T)</option>
                    </select>
                  </div>

                  <div>
                    <label className="text-sm font-medium mb-2 block">Moyenne au Bac</label>
                    <Input
                      type="number"
                      step="0.01"
                      placeholder="Ex: 14.5"
                      value={structuredData.moyenne}
                      onChange={(e) => setStructuredData({ ...structuredData, moyenne: e.target.value })}
                      className="text-lg"
                    />
                  </div>

                  <div>
                    <label className="text-sm font-medium mb-2 block">Filière Souhaitée</label>
                    <Input
                      placeholder="Ex: Informatique, Médecine, Droit..."
                      value={structuredData.filiere}
                      onChange={(e) => setStructuredData({ ...structuredData, filiere: e.target.value })}
                      className="text-lg"
                    />
                  </div>

                  <div>
                    <label className="text-sm font-medium mb-2 block">Budget Maximum (FCFA/an)</label>
                    <Input
                      type="number"
                      placeholder="Ex: 500000"
                      value={structuredData.budget}
                      onChange={(e) => setStructuredData({ ...structuredData, budget: e.target.value })}
                      className="text-lg"
                    />
                  </div>

                  <div>
                    <label className="text-sm font-medium mb-2 block">Région Préférée</label>
                    <select
                      value={structuredData.region}
                      onChange={(e) => setStructuredData({ ...structuredData, region: e.target.value })}
                      className="w-full p-3 border rounded-lg focus:ring-2 focus:ring-indigo-500"
                    >
                      <option value="Dakar">Dakar</option>
                      <option value="Thiès">Thiès</option>
                      <option value="Saint-Louis">Saint-Louis</option>
                      <option value="Ziguinchor">Ziguinchor</option>
                      <option value="Bambey">Bambey</option>
                    </select>
                  </div>

                  <div className="flex items-center gap-3">
                    <input
                      type="checkbox"
                      id="logement"
                      checked={structuredData.logement}
                      onChange={(e) => setStructuredData({ ...structuredData, logement: e.target.checked })}
                      className="w-5 h-5 text-indigo-600 rounded"
                    />
                    <label htmlFor="logement" className="text-sm font-medium flex items-center gap-2">
                      <Home className="h-4 w-4" />
                      Besoin de logement
                    </label>
                  </div>

                  <div className="space-y-3 pt-4 border-t md:col-span-2">
                    <h3 className="text-sm font-medium text-gray-700">Vos Priorités (Impact sur le résultat)</h3>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      {['filiere', 'region', 'budget'].map((criteria) => (
                        <div key={criteria} className="space-y-1">
                          <label className="text-xs capitalize text-gray-600">{criteria}</label>
                          <select
                            className="w-full p-2 border rounded-md text-sm"
                            value={criteriaWeights[criteria]}
                            onChange={(e) => setCriteriaWeights({ ...criteriaWeights, [criteria]: parseFloat(e.target.value) })}
                          >
                            <option value="0.5">Peu important</option>
                            <option value="1.0">Normal</option>
                            <option value="1.5">Important</option>
                            <option value="2.0">Très important</option>
                          </select>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* Bouton Submit avec animation */}
              <Button
                onClick={handleSubmit}
                disabled={loading}
                size="lg"
                className={`w-full text-lg h-14 relative overflow-hidden transition-all duration-300 ${loading
                  ? 'bg-indigo-500'
                  : 'bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 hover:scale-[1.02] hover:shadow-xl hover:shadow-indigo-300/50'
                  }`}
              >
                {loading ? (
                  <div className="flex items-center gap-3">
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    <span>L'IA cherche les meilleures universités pour vous...</span>
                  </div>
                ) : (
                  <div className="flex items-center gap-2">
                    <Sparkles className="h-5 w-5 animate-pulse" />
                    <span>{mode === 'file' ? 'Analyser le PDF' : 'Obtenir mes recommandations'}</span>
                    <Zap className="h-5 w-5" />
                  </div>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>

        {error && (
          <div className="text-center text-destructive font-medium bg-destructive/10 p-4 rounded-lg max-w-2xl mx-auto">
            {error}
          </div>
        )}

        {/* Profile Analyzed & Context Extracted */}
        {profileAnalyzed && (
          <div className="max-w-4xl mx-auto space-y-4">
            <Card className="bg-gradient-to-r from-indigo-50 to-purple-50 border-indigo-200">
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <Users className="h-5 w-5 text-indigo-600" />
                  Intelligence Contextuelle
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <p className="text-sm text-muted-foreground mb-2">Profil analysé :</p>
                  <p className="text-sm italic bg-white p-3 rounded">{profileAnalyzed}</p>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Recommendations */}
        {recommendations.length > 0 && (
          <div className="space-y-6">
            <h2 className="text-3xl font-bold text-center flex items-center justify-center gap-3">
              <BookOpen className="h-8 w-8 text-indigo-600" />
              Vos 5 Meilleures Options
            </h2>

            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3 max-w-6xl mx-auto">
              {recommendations.map((rec, index) => {
                const budgetInfo = getBudgetIndicator(rec.cout)
                const scorePercent = Math.min(rec.score * 100, 100)

                return (
                  <Card
                    key={index}
                    className="hover:shadow-2xl transition-all duration-300 border-t-4 border-t-indigo-600 relative overflow-hidden group hover:scale-105"
                  >
                    {/* Rank Badge */}
                    <div className="absolute top-0 right-0 bg-gradient-to-br from-indigo-600 to-purple-600 text-white px-4 py-2 rounded-bl-xl text-sm font-bold shadow-lg">
                      #{index + 1}
                    </div>

                    {/* Score Bar */}
                    <div className="absolute top-0 left-0 w-full h-1.5 bg-gray-200">
                      <div
                        className="h-full bg-gradient-to-r from-green-400 to-green-600 transition-all duration-500"
                        style={{ width: `${scorePercent}%` }}
                      />
                    </div>

                    <CardHeader className="pt-8">
                      <CardTitle className="text-xl text-indigo-700 flex items-center gap-2">
                        <Building2 className="h-5 w-5" />
                        {rec.nom}
                      </CardTitle>
                      <CardDescription className="flex items-center gap-1 text-base">
                        <MapPin className="h-4 w-4" /> {rec.localisation}
                      </CardDescription>
                    </CardHeader>

                    <CardContent className="space-y-4">
                      <div>
                        <p className="text-xs text-muted-foreground uppercase font-semibold">Filière</p>
                        <p className="font-bold text-lg">{rec.filiere}</p>
                      </div>

                      <div>
                        <p className="text-xs text-muted-foreground uppercase font-semibold">Faculté</p>
                        <Badge variant="secondary" className="text-sm">{rec.faculte}</Badge>
                      </div>

                      {rec.explanation && (
                        <div className="bg-indigo-50 p-3 rounded-lg border border-indigo-100">
                          <p className="text-xs text-indigo-600 font-bold mb-1 flex items-center gap-1">
                            <Sparkles className="h-3 w-3" />
                            Pourquoi cette recommandation ?
                          </p>
                          <p className="text-sm text-indigo-900 italic">
                            "{rec.explanation}"
                          </p>
                        </div>
                      )}

                      {/* Coût avec indicateur budget */}
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <Wallet className="h-4 w-4 text-green-600" />
                            <span className="font-bold text-gray-700">{rec.cout.toLocaleString()} FCFA</span>
                          </div>
                        </div>
                        <div className={`text-xs px-2 py-1 rounded border ${budgetInfo.color} font-medium`}>
                          {budgetInfo.text}
                        </div>
                      </div>

                      {/* Score avec barre de progression */}
                      <div className="space-y-1">
                        <div className="flex justify-between text-sm">
                          <span className="text-muted-foreground">Pertinence</span>
                          <span className="font-bold text-indigo-600">{scorePercent.toFixed(0)}%</span>
                        </div>
                        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 transition-all duration-700"
                            style={{ width: `${scorePercent}%` }}
                          />
                        </div>
                      </div>

                      {/* Feedback buttons */}
                      <div className="flex justify-center gap-4 pt-2 border-t">
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-10 px-4 hover:text-green-600 hover:bg-green-50 gap-2"
                          onClick={() => handleFeedback(rec.id, 'like')}
                        >
                          <ThumbsUp className="h-4 w-4" /> J'aime
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-10 px-4 hover:text-red-600 hover:bg-red-50 gap-2"
                          onClick={() => handleFeedback(rec.id, 'dislike')}
                        >
                          <ThumbsDown className="h-4 w-4" /> Pas pour moi
                        </Button>
                      </div>

                      {rec.capacite_logement > 1000 && (
                        <div className="flex items-center gap-2 text-sm text-blue-600 bg-blue-50 p-2 rounded">
                          <Home className="h-4 w-4" />
                          <span>Logement disponible</span>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                )
              })}
            </div>
          </div>
        )}
      </div>

      {/* Bouton flottant "Modifier mon profil" */}
      {showScrollTop && (
        <button
          onClick={scrollToTop}
          className="fixed bottom-6 right-6 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-3 rounded-full shadow-lg hover:shadow-xl transition-all duration-300 flex items-center gap-2 z-50 animate-bounce"
        >
          <ArrowUp className="h-5 w-5" />
          <span className="font-medium">Modifier mon profil</span>
        </button>
      )}
    </div>
  )
}

export default App
