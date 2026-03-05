nextflow.enable.dsl=2

include { WF_BASELINES } from './subworkflows/local/baselines'
include { WF_PLM }       from './subworkflows/local/plm'
include { WF_GLM }       from './subworkflows/local/glm'
include { WF_CLUSTER }   from './subworkflows/local/cluster'
include { WF_CLASSIFY }  from './subworkflows/local/classify'
include { WF_GPNSTAR_PREP } from './subworkflows/local/gpnstar_prep'
include { WF_GPNSTAR } from './subworkflows/local/gpnstar'
include { WF_KOZAK }     from './subworkflows/local/kozak'
include { WF_CODON }     from './subworkflows/local/codon'
include { WF_FUSE_FEATURES } from './subworkflows/local/fuse_features'

workflow {
    
    def steps = params.steps.split(/\s*,\s*/).collect{ it.trim().toLowerCase() }.findAll{ it }
    Channel.fromPath(params.input_tsv).set { CH_INPUT }

    // Always compute baselines unless explicitly excluded
    def run_baselines = steps.contains('baselines') || (!steps || steps.isEmpty())

    CH_BASE_FEATS = Channel.empty()
    CH_KOZAK = Channel.empty()
    CH_CODON = Channel.empty()
    CH_GPNSTAR = Channel.empty()
    CH_GPNSTAR_PREP = Channel.empty()
    CH_CODON = Channel.empty()
    CH_PLM_FEATS  = Channel.empty()
    CH_GLM_FEATS  = Channel.empty()

    if (run_baselines) {
        CH_BASE_FEATS = WF_BASELINES(CH_INPUT, params.outdir)
    }

    if (steps.contains('plm')) {
        CH_PLM_FEATS = WF_PLM(CH_INPUT, params.outdir)
    }

    if (steps.contains('glm')) {
        CH_GLM_FEATS = WF_GLM(CH_INPUT, params.outdir)
    }
    if (steps.contains('gpnstar_prep')) {
        CH_GPNSTAR_PREP = WF_GPNSTAR_PREP(CH_INPUT, params.outdir)
    }
    if (steps.contains('gpnstar')) {
        CH_GPNSTAR = WF_GPNSTAR(CH_INPUT, params.outdir)
    }
    if (steps.contains('kozak')) {
        CH_KOZAK = WF_KOZAK(CH_INPUT, params.outdir)
    }
    if (steps.contains('codon')) {
        CH_CODON = WF_CODON(CH_INPUT, params.outdir)
    }

    // Choose base feature source for downstream steps
    def choose = params.features_source.toLowerCase()
    CH_PLM_FEATS
        .mix(CH_GLM_FEATS)
        .mix(CH_BASE_FEATS)
        .collect()
        .map { lst ->
            def byName = [:]
            lst.each { tuple -> if (tuple) { byName[(tuple[0] as String)] = tuple[1] } }
            def chosen
            if (choose == 'plm' && byName['plm']) chosen = ['plm', byName['plm']]
            else if (choose == 'glm' && byName['glm']) chosen = ['glm', byName['glm']]
            else if (choose == 'baselines' && byName['baselines']) chosen = ['baselines', byName['baselines']]
            else {
                if (byName['plm']) chosen = ['plm', byName['plm']]
                else if (byName['glm']) chosen = ['glm', byName['glm']]
                else chosen = ['baselines', byName['baselines']]
            }
            return chosen
        }
        .set { CH_CHOSEN_FEATS }

    // Fuse with optional modules (kozak/codon)
    CH_CHOSEN_FEATS
        .mix(CH_KOZAK)
        .mix(CH_CODON)
        .mix(CH_GPNSTAR)
        .set { CH_TO_FUSE }

    CH_FUSED = WF_FUSE_FEATURES(CH_TO_FUSE, params.outdir)

    if (steps.contains('cluster')) {
        WF_CLUSTER(CH_FUSED, params.outdir)
    }

    if (steps.contains('classify')) {
        WF_CLASSIFY(CH_FUSED, CH_INPUT, params.outdir)
    }
}
