process MOD_GPNSTAR_PREP {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/gpnstar_prep" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/base.yml"

    input:
    path INPUT_TSV
    val OUTDIR

    output:
    tuple val('gpnstar_prep'), path('gpnstar_regions.bed'), path('gpnstar_map.tsv') into OUT

    script:
    """
    python3 \
      $projectDir/bin/gpnstar_prep_regions.py \
      --input $INPUT_TSV \
      --output_bed gpnstar_regions.bed \
      --output_map gpnstar_map.tsv \
      --window ${params.gpnstar_window}
    """
}
