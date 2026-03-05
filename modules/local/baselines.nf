process MOD_BASELINES {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/baselines" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/base.yml"

    input:
    path INPUT_TSV
    val OUTDIR

    output:
    tuple val('baselines'), path('baselines.tsv') into OUT

    script:
    """
    python3 \ 
      $projectDir/bin/baselines.py \
      --input $INPUT_TSV \
      --output baselines.tsv
    """
}
